import json
import time
from collections.abc import AsyncIterator
from starlette.responses import StreamingResponse
from elrahapi.authentication.authentication_manager import AuthenticationManager
from elrahapi.database.session_manager import SessionManager
from elrahapi.exception.custom_http_exception import CustomHttpException
from elrahapi.utility.types import ElrahSessionManager
from elrahapi.websocket.connection_manager import ConnectionManager
from fastapi.responses import JSONResponse
from starlette.responses import Response

from fastapi import Request, status


async def get_response_and_process_time(
    request: Request, call_next=None, response: Response | None = None
):
    if call_next is None:
        process_time = (
            time.time() - request.state.start_time
            if hasattr(request.state, "start_time")
            else None
        )
        return [response, process_time]
    else:
        start_time = time.time()
        current_response = await call_next(request)
        process_time = time.time() - start_time
    return [current_response, process_time]


async def save_log(
    request: Request,
    LogModel,
    session_manager: SessionManager,
    call_next=None,
    error=None,
    response: Response | None = None,
    websocket_manager: ConnectionManager | None = None,
    authentication: AuthenticationManager | None = None,
):
    exclude_paths = {"/openapi.json", "/docs", "/redoc", "/favicon.ico"}

    if request.url.path in exclude_paths:
        return None if call_next is None else await call_next(request)

    response, process_time = await get_response_and_process_time(
        request, call_next, response
    )

    if response is None:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Unexpected error", "details": "No response found"},
        )

    if error is None and (response.status_code < 200 or response.status_code > 299):
        if isinstance(response, StreamingResponse):
            error = await read_response_body(response)
        request.state.error = error

    if request.client is None:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Unexpected error", "details": "No client found"},
        )

    session = None
    try:
        session = session_manager.get_session()
    except CustomHttpException as che:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Unexpected error", "details": che.http_exception.detail},
        )

    if not session:
        return response

    try:
        subject = None
        auth_error = None
        if authentication is not None:
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.startswith("Bearer "):
                token = auth_header[len("Bearer ") :]
                try:
                    subject = authentication.get_sub_from_token(token=token)
                except CustomHttpException as che:
                    auth_error = che.http_exception.detail

        error_message = error if error is not None else auth_error

        log = LogModel(
            process_time=process_time,
            status_code=response.status_code,
            url=str(request.url),
            method=request.method,
            error_message=error_message,
            remote_address=str(request.client.host),
        )
        if hasattr(LogModel, "USER_FK_NAME"):
            setattr(log, LogModel.USER_FK_NAME, subject)

        session.add(log)
        await session_manager.commit_and_refresh_object(session=session, object=log)

        if error is not None and websocket_manager is not None:
            message = (
                f"An error occurred during the request with the status code "
                f"{response.status_code}, please check the log {log.id} for more information"
            )
            await websocket_manager.broadcast(message)

        return response
    except Exception as err:
        await session_manager.rollback_session(session)
        error_message = f"An unexpected error occurred during saving log: {err}"
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Unexpected error", "details": error_message},
        )
    finally:
        await session_manager.close_session(session)


def _to_bytes(chunk: object) -> bytes:
    if isinstance(chunk, bytes):
        return chunk
    if isinstance(chunk, memoryview):
        return chunk.tobytes()
    if isinstance(chunk, str):
        return chunk.encode("utf-8")
    if hasattr(chunk, "body"):
        raw = getattr(chunk, "body")
        return _to_bytes(raw)
    return bytes(chunk)  # type: ignore[arg-type]


async def recreate_async_iterator(body: bytes) -> AsyncIterator[bytes]:
    yield body


async def read_response_body(response: StreamingResponse) -> str | None:
    chunks: list[bytes] = []
    async for chunk in response.body_iterator:
        chunks.append(_to_bytes(chunk))

    body = b"".join(chunks)
    response.body_iterator = recreate_async_iterator(body)

    if not body:
        return None

    try:
        body_json = json.loads(body.decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        return None

    if isinstance(body_json, dict) and "detail" in body_json:
        return str(body_json["detail"])

    return None
