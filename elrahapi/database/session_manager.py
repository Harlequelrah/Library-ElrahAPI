import asyncio
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy import Select

from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.utility.types import ElrahSession, elrah_session_maker
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from fastapi import status
from abc import ABC


class UnitOfSession:
    def __init__(self, session_manager: SessionManager, session: ElrahSession):
        self.session_manager = session_manager
        self.session = session

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        try:
            if exc_type is None:
                await self.session_manager.commit_session(self.session)
            else:
                await self.session_manager.rollback_session(self.session)
        finally:
            await self.session_manager.close_session(self.session)
        return False


class SessionManager(ABC):

    def __init__(
        self,
    ) -> None:
        self.__session_maker = None

    async def rollback_session(self, session: ElrahSession):
        pass

    async def close_session(self, session: ElrahSession):
        pass

    async def commit_session(self, session: ElrahSession):
        pass

    async def execute_session(self,session:ElrahSession,stmt:Any):
        pass

    async def refresh_object(
        self,
        session: ElrahSession,
        object: Any,
    ):
        pass

    async def delete_object(self, session: ElrahSession, object: Any):
        pass

    async def delete_object_and_commit(self, session: ElrahSession, object: Any):
        await self.delete_object(session=session, object=object)
        await self.commit_session(session=session)

    async def commit_and_refresh_object(self, session: ElrahSession, object: Any):
        await self.commit_session(session=session)
        await self.refresh_object(session=session, object=object)

    def get_session(self):
        try:
            if self.__session_maker:
                session = self.__session_maker()
                return session
        except Exception as e:
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error while getting session: {str(e)}",
            )

    async def yield_session(self):
        pass


class SyncSessionManager(SessionManager):
    def __init__(self, session_maker: sessionmaker[Session]) -> None:
        self.__session_maker = session_maker

    @property
    def session_maker(self) -> sessionmaker[Session]:
        return self.__session_maker

    @session_maker.setter
    def session_maker(self, session_maker: sessionmaker[Session]) -> None:
        self.__session_maker = session_maker

    async def rollback_session(self, session: Session):
        session.rollback()

    async def close_session(self, session: Session):
        session.close()

    async def refresh_object(self, session: Session, object: Any):
        session.refresh(object)

    async def delete_object(self, session: Session, object: Any):
        session.delete(object)

    @asynccontextmanager
    async def yield_session(self):
        session = self.__session_maker()
        yield session

    async def execute_session(self, session: Session, stmt: Any):
        session.execute(stmt)

    # def get_session(self):
    #     try:
    #         session = self.__session_maker()
    #         return session
    #     except Exception as e:
    #         raise_custom_http_exception(
    #             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #             detail=f"Error while getting session: {str(e)}",
    #         )


class AsyncSessionManager(SessionManager):
    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self.__session_maker = session_maker

    @property
    def session_maker(self) -> async_sessionmaker[AsyncSession]:
        return self.__session_maker

    @session_maker.setter
    def session_maker(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self.__session_maker = session_maker

    async def rollback_session(self, session: AsyncSession):
        await session.rollback()

    async def close_session(self, session: AsyncSession):
        await session.close()

    async def refresh_object(self, session: AsyncSession, object: Any):
        await session.refresh(object)

    async def delete_object(self, session: AsyncSession, object: Any):
        await session.delete(object)

    @asynccontextmanager
    async def yield_session(self):
        async with self.__session_maker() as session:
            yield session

    async def execute_session(self, session: AsyncSession, stmt: Any):
        await session.execute(stmt)

    # def get_session(self):
    #     try:
    #         session = self.__session_maker()
    #         return session
    #     except Exception as e:
    #         raise_custom_http_exception(
    #             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #             detail=f"Error while getting session: {str(e)}",
    #         )
