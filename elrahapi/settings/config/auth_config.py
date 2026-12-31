from fastapi.security import OAuth2PasswordBearer

from app.settings.auth.cruds import user_crud_models
from app.settings.config.database_config import session_manager
from app.settings.config.env_config import settings
from elrahapi.authentication.auth_handler import (
    AuthHandler,
    Oauth2PasswordBearerHandler,
)
from elrahapi.authentication.authentication_manager import AuthenticationManager
from elrahapi.authentication.authentication_namespace import TOKEN_URL

security = OAuth2PasswordBearer(TOKEN_URL)


auth_handler = Oauth2PasswordBearerHandler(settings=settings, security=security)


setattr(
    user_crud_models.sqlalchemy_model,
    "MAX_ATTEMPT_LOGIN",
    settings.user_max_attempt_login,
)

authentication = authentication = AuthenticationManager(
    auth_handler=auth_handler,
    session_manager=session_manager,
    authentication_models=user_crud_models,
)
