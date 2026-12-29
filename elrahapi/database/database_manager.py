import asyncio

from elrahapi.database.session_manager import (
    AsyncSessionManager,
    SessionManager,
    SyncSessionManager,
)
from elrahapi.elrahsettings.models import ElrahSettings
from sqlalchemy import MetaData, create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.decl_api import DeclarativeMeta


class DatabaseManager:

    def __init__(
        self,
        settings: ElrahSettings,
    ):
        self.__settings = settings
        self.__environment = settings.environment
        self.__database = settings.database
        self.__database_username = settings.database_username
        self.__database_password = settings.database_password.get_secret_value()
        self.__database_connector = settings.database_connector
        self.__database_async_connector = settings.database_async_connector
        self.__database_name = self.setup_database_name(settings.database_name)
        self.__database_server = settings.database_server
        self.__is_async_env = (
            True
            if settings.is_async_env is True and self.__database_async_connector
            else False
        )

    @property
    def settings(self):
        return self.__settings

    @property
    def environment(self):
        return self.__environment

    @environment.setter
    def environment(self, environment: str):
        self.__environment = environment

    def setup_database_name(self, database_name) -> str:
        if self.__environment == "test":
            return "test_database"
        else:
            if self.__database == "sqlite" and not database_name:
                return "database"
            else:
                return database_name

    @property
    def database_username(self):
        return self.__database_username

    @database_username.setter
    def database_username(self, database_username: str):
        self.__database_username = database_username

    @property
    def database(self):
        return self.__database

    @database.setter
    def database(self, database: str):
        self.__database = database

    @property
    def database_async_connector(self):
        return self.__database_async_connector

    @database_async_connector.setter
    def database_async_connector(self, database_async_connector: str):
        self.__database_async_connector = database_async_connector

    @property
    def database_password(self):
        return self.__database_password

    @database_password.setter
    def database_password(self, database_password: str):
        self.__database_password = database_password

    @property
    def database_connector(self):
        return self.__database_connector

    @database_connector.setter
    def database_connector(self, database_connector: str):
        self.__database_connector = database_connector

    @property
    def database_name(self):
        return self.__database_name

    @database_name.setter
    def database_name(self, database_name: str):
        self.__database_name = self.setup_database_name(database_name)

    @property
    def database_server(self):
        return self.__database_server

    @database_server.setter
    def database_server(self, database_server: str):
        self.__database_server = database_server

    @property
    def is_async_env(self) -> bool:
        return self.__is_async_env

    @is_async_env.setter
    def is_async_env(self, is_async_env: bool):
        self.__is_async_env = is_async_env

    @property
    def database_url(self) -> str:
        if self.is_async_env:
            if self.__database == "sqlite":
                return "sqlite+aiosqlite://"
            return f"{self.database_connector}+{self.database_async_connector}://{self.database_username}:{self.database_password}@{self.database_server}"
        else:
            if self.__database == "sqlite":
                return "sqlite://"
            else:
                return f"{self.database_connector}://{self.database_username}:{self.database_password}@{self.database_server}"

    @property
    def sqlalchemy_url(self):
        db = f"{self.database_url}/{self.database_name}"
        if self.__database != "sqlite":
            return db
        else:
            return f"{db}.db"

    @property
    def engine(self):
        engine = create_engine(self.sqlalchemy_url, pool_pre_ping=True)
        return engine

    @property
    def async_engine(self):
        engine = create_async_engine(self.sqlalchemy_url, pool_pre_ping=True)
        return engine

    def create_session_manager(self) -> SessionManager:
        session_manager = SessionManager()
        if self.is_async_env:
            sessionLocal = async_sessionmaker(
                autoflush=False,
                bind=self.async_engine,
            )
            session_manager = AsyncSessionManager(session_maker=sessionLocal)
        else:
            sessionLocal = sessionmaker(autoflush=False, bind=self.engine)
            session_manager = SyncSessionManager(session_maker=sessionLocal)
        return session_manager

    async def create_async_tables(self, target_metadata: MetaData):
        async with self.async_engine.begin() as conn:
            await conn.run_sync(target_metadata.create_all)

    def drop_tables(self, target_metadata: MetaData):
        target_metadata.drop_all(bind=self.engine)

    def create_target_metadata(self, bases: list[DeclarativeMeta]):
        target_metadata = MetaData()
        for base in bases:
            for table in sorted(
                base.metadata.tables.values(), key=lambda t: len(t.foreign_keys)
            ):
                table.tometadata(target_metadata)
        return target_metadata

    async def create_tables(self, target_metadata: MetaData):
        if self.is_async_env:
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(self.create_async_tables(target_metadata))
            except RuntimeError:
                asyncio.run(self.create_async_tables(target_metadata))
            except Exception:
                pass
            finally:
                await self.async_engine.dispose()
        else:
            try:
                target_metadata.create_all(bind=self.engine)
            except Exception as e:
                print(f"{str(e)}")
                pass
            finally:
                self.engine.dispose()
