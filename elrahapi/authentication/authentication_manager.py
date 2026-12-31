from datetime import datetime, timedelta, timezone
from typing import Any

from elrahapi.authentication.auth_handler import AuthHandler
from elrahapi.authentication.authentication_namespace import (
    ACCESS_TOKEN_EXPIRATION,
    REFRESH_TOKEN_EXPIRATION,
    TEMP_TOKEN_EXPIRATION,
)
from elrahapi.authentication.token import (
    AccessToken,
    FullTempToken,
    RefreshToken,
    TempToken,
    Token,
    TokenType,
)
from elrahapi.crud.crud_models import CrudModels
from elrahapi.database.session_manager import SessionManager
from elrahapi.exception.auth_exception import (
    INACTIVE_USER_CUSTOM_HTTP_EXCEPTION,
    INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION,
)
from elrahapi.exception.custom_http_exception import CustomHttpException
from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.utility.types import ElrahSession
from elrahapi.utility.utils import exec_stmt
from sqlalchemy import select
from sqlalchemy.sql import or_

from fastapi import Depends, status


class AuthenticationManager:

    def __init__(
        self,
        authentication_models: CrudModels,
        session_manager: SessionManager,
        auth_handler: AuthHandler,
    ):
        self.__auth_handler = auth_handler
        self.__authentication_models: CrudModels = authentication_models
        self.__refresh_token_expiration = (
            self.__auth_handler.settings.refresh_token_expiration
            if self.__auth_handler.settings.refresh_token_expiration
            else REFRESH_TOKEN_EXPIRATION
        )
        self.__access_token_expiration = (
            self.__auth_handler.settings.access_token_expiration
            if self.__auth_handler.settings.access_token_expiration
            else ACCESS_TOKEN_EXPIRATION
        )
        self.__temp_token_expiration = (
            self.__auth_handler.settings.temp_token_expiration
            if self.__auth_handler.settings.temp_token_expiration
            else TEMP_TOKEN_EXPIRATION
        )

        self.__session_manager: SessionManager = session_manager

    @property
    def session_manager(self) -> SessionManager:
        return self.__session_manager

    @session_manager.setter
    def session_manager(self, session_manager: SessionManager):
        self.__session_manager = session_manager

    @property
    def auth_handler(self):
        return self.__auth_handler

    @auth_handler.setter
    def auth_handler(self, auth_handler: AuthHandler):
        self.__auth_handler = auth_handler

    @property
    def authentication_models(self):
        return self.__authentication_models

    @authentication_models.setter
    def authentication_models(self, authentication_models: CrudModels):
        self.__authentication_models = authentication_models

    @property
    def access_token_expiration(self):
        return self.__access_token_expiration

    @access_token_expiration.setter
    def access_token_expiration(self, access_token_expiration: int):
        self.__access_token_expiration = access_token_expiration

    @property
    def refresh_token_expiration(self):
        return self.__refresh_token_expiration

    @refresh_token_expiration.setter
    def refresh_token_expiration(self, refresh_token_expiration: int):
        self.__refresh_token_expiration = refresh_token_expiration

    def get_token_duration(self, token_type: TokenType) -> int:
        if token_type == TokenType.ACCESS_TOKEN:
            duration = self.__access_token_expiration
        elif token_type == TokenType.REFRESH_TOKEN:
            duration = self.__refresh_token_expiration
        else:
            duration = self.__temp_token_expiration
        return int(duration)

    def create_token(
        self, data: dict, token_type: TokenType, expires_delta: timedelta | None = None
    ) -> dict:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            milliseconds: int = self.get_token_duration(token_type=token_type)
            expire = datetime.now(timezone.utc) + timedelta(milliseconds=milliseconds)
        iat = datetime.now(timezone.utc)
        to_encode.update({"exp": expire, "iat": iat})
        if self.__auth_handler.settings.issuer:
            to_encode.update({"iss": self.__auth_handler.settings.issuer})
        if self.__auth_handler.settings.audience:
            to_encode.update({"aud": self.__auth_handler.settings.audience})
        encode_jwt = self.__auth_handler.jwt_encode(to_encode=to_encode)
        token_dict = {token_type.value: encode_jwt, "token_type": "bearer"}
        if token_type == TokenType.FULL_TEMP_TOKEN:
            token_dict["message"] = data["message"]
            token_dict["status"] = data["status"]
        return token_dict

    async def change_user_state(self, pk: Any, session: ElrahSession):
        try:
            pk_attr = self.__authentication_models.get_pk()
            stmt = select(self.__authentication_models.sqlalchemy_model).where(
                pk_attr == pk
            )
            result = await exec_stmt(stmt=stmt, session=session)
            user = result.scalar_one_or_none()
            if user:
                user.change_user_state()
                await self.session_manager.commit_and_refresh_object(
                    session=session, object=user
                )
            else:
                detail = "User Not Found"
                raise_custom_http_exception(
                    status_code=status.HTTP_404_NOT_FOUND, detail=detail
                )
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error while changing user state: {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def get_user_by_sub(self, sub: str | int, session: ElrahSession):
        try:
            pk_attr = self.__authentication_models.get_pk()
            email_attr = getattr(self.__authentication_models.sqlalchemy_model, "email")

            username_attr = getattr(
                self.__authentication_models.sqlalchemy_model, "username"
            )

            if isinstance(sub, str) and sub.isdigit():
                sub = int(sub)
            if isinstance(sub, int):
                stmt = select(self.__authentication_models.sqlalchemy_model).where(
                    pk_attr == sub
                )
            else:
                stmt = select(self.__authentication_models.sqlalchemy_model).where(
                    or_(email_attr == sub, username_attr == sub)
                )
            result = await exec_stmt(stmt=stmt, session=session)
            user = result.scalar_one_or_none()
            if user is None:
                raise INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION
            return user
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error while getting user by sub: {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def is_authorized(
        self,
        sub: str | int,
        session: ElrahSession,
        privilege_name: str | None = None,
        role_name: str | None = None,
    ) -> bool:
        try:
            user = await self.get_user_by_sub(sub=sub, session=session)
            if role_name and user:
                return user.has_role(role_name=role_name)
            elif privilege_name and user:
                return user.has_privilege(privilege_name)
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = "Error while checking authorization: " + str(e)
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )
        # finally:
        #     await self.session_manager.close_session(session=session)

    def get_sub_from_token(self, token: str) -> str | int | None:
        payload = self.__auth_handler.validate_token(token)
        sub = None
        if payload:
            sub = payload.get("sub")
        if sub and sub.isdigit():
            sub = int(sub)
        return sub

    def check_authorization(
        self,
        privilege_name: str | None = None,
        role_name: str | None = None,
    ):
        async def auth_result(
            token: str = Depends(self.__auth_handler.get_access_token),
            session: ElrahSession = Depends(self.session_manager.yield_session),
        ):
            sub = self.get_sub_from_token(token=token)
            if role_name and sub:
                return await self.is_authorized(
                    session=session,
                    sub=sub,
                    role_name=role_name,
                )
            elif privilege_name and sub:
                return await self.is_authorized(
                    sub=sub,
                    session=session,
                    privilege_name=privilege_name,
                )
            elif (role_name and privilege_name) or (
                not role_name and not privilege_name
            ):
                raise_custom_http_exception(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Either role or privilege must be provided, not both or any",
                )
            else:
                raise_custom_http_exception(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Sub must be provided , Maybe User is not authenticated",
                )

        return auth_result

    def check_authorizations(
        self,
        privileges_name: list[str] | None = None,
        roles_name: list[str] | None = None,
    ) -> list:
        authorizations = []
        if privileges_name:
            for privilege_name in privileges_name:
                authorizations.append(
                    self.check_authorization(privilege_name=privilege_name)
                )
        if roles_name:
            for role_name in roles_name:
                authorizations.append(self.check_authorization(role_name=role_name))
        return authorizations

    def build_login_token(
        self, access_token_data: dict, refresh_token_data: dict
    ) -> Token:
        access_token = self.create_token(
            data=access_token_data, token_type=TokenType.ACCESS_TOKEN
        )
        refresh_token = self.create_token(
            data=refresh_token_data, token_type=TokenType.REFRESH_TOKEN
        )
        token_data = {
            TokenType.ACCESS_TOKEN.value: access_token.get(
                TokenType.ACCESS_TOKEN.value
            ),
            TokenType.REFRESH_TOKEN.value: refresh_token.get(
                TokenType.REFRESH_TOKEN.value
            ),
            "token_type": "bearer",
        }
        token = Token.model_validate(token_data)
        return token

    async def authenticate_user(
        self,
        password: str,
        session: ElrahSession,
        sub: str | None = None,
    ):
        try:
            if sub is None:
                raise INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION
            user = await self.get_user_by_sub(session=session, sub=sub)
            if user:
                if not user.check_password(password):
                    user.try_login(False)
                    await self.session_manager.commit_and_refresh_object(
                        session=session, object=user
                    )
                    raise INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION
                if not user.is_active:
                    raise INACTIVE_USER_CUSTOM_HTTP_EXCEPTION
                user.try_login(True)
                await self.session_manager.commit_and_refresh_object(
                    session=session, object=user
                )
                return user
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error while authenticating user: {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def refresh_token(
        self, session: ElrahSession, refresh_token_data: RefreshToken
    ):
        try:
            sub = self.get_sub_from_token(token=refresh_token_data.refresh_token)
            if sub is None:
                raise INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION
            user = await self.get_user_by_sub(sub=sub, session=session)
            access_token_expiration = timedelta(
                milliseconds=self.__access_token_expiration
            )
            if user:
                data = user.build_access_token_data(authentication=self)
                access_token = self.create_token(
                    data=data,
                    expires_delta=access_token_expiration,
                    token_type=TokenType.ACCESS_TOKEN,
                )
                return access_token
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error while refreshing token: {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def is_existing_user(self, session: ElrahSession, sub: str):
        user = await self.get_user_by_sub(sub=sub, session=session)
        return user is not None

    async def read_one_user(self, session: ElrahSession, sub: str):
        try:
            user = await self.get_user_by_sub(sub=sub, session=session)
            return user
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error while reading user with sub {sub} , details : {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def change_password(
        self, session: ElrahSession, sub: str, current_password: str, new_password: str
    ):
        current_user = await self.authenticate_user(
            password=current_password,
            sub=sub,
            session=session,
        )
        if current_user:
            current_user.password = new_password
        await self.session_manager.commit_and_refresh_object(
            session=session, object=current_user
        )
