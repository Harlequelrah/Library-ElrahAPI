from typing import TypeAlias

# from elrahapi.database.session_manager import SyncSessionManager, AsyncSessionManager
from elrahapi.authentication.token import (
    AccessToken,
    FullTempToken,
    RefreshToken,
    TempToken,
    Token,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import Session, sessionmaker

# from elrahapi.relationship import (
#     ManyToManyClassRelationship,
#     ManyToManyTableRelationship,
#     OneToManyRelationship,
#     OneToOneRelationship,
#     ManyToOneRelationship,
# )

ElrahSession: TypeAlias = Session | AsyncSession
elrah_session_maker: TypeAlias = (
    sessionmaker[Session] | async_sessionmaker[AsyncSession]
)
# ElrahSessionManager: TypeAlias = SyncSessionManager | AsyncSessionManager
ElrahToken: TypeAlias = AccessToken | RefreshToken | FullTempToken | TempToken | Token
# RelationsClass: TypeAlias = (
#     ManyToManyClassRelationship
#     | ManyToManyTableRelationship
#     | OneToManyRelationship
#     | OneToOneRelationship
#     | ManyToOneRelationship
# )
