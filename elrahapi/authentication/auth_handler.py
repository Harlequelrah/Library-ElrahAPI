from abc import ABC
from fastapi import Depends, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
    OAuth2PasswordBearer,
)
from jose import ExpiredSignatureError, jwt, JWTError

from elrahapi.elrahsettings.models import ElrahSettings
from elrahapi.exception.auth_exception import INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION
from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.security.secret import define_algorithm_and_key


class AuthHandler(ABC):
    def __init__(self, settings: ElrahSettings):
        self.__settings = settings
        self.__algorithm, self.__secret_key = define_algorithm_and_key(
            self.__settings.secret_key.get_secret_value(),
            self.__settings.algorithm,
        )

    @property
    def security(self):
        return None

    @property
    def get_access_token(self):
        return None

    @property
    def settings(self):
        return self.__settings

    @settings.setter
    def settings(self, settings: ElrahSettings):
        self.__settings = settings

    @property
    def algorithm(self):
        return self.__algorithm

    @algorithm.setter
    def algorithms(self, algorithm: str):
        self.__algorithm = algorithm

    def validate_token(
        self,
        token: str,
    ):
        try:
            payload = jwt.decode(token, self.__secret_key, algorithms=self.__algorithm)
            return payload
        except ExpiredSignatureError as experr:
            raise_custom_http_exception(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Token has expired : {str(experr)}",
            )
        except JWTError as jwterr:
            raise_custom_http_exception(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token : {str(jwterr)}",
            )
        except Exception as err:
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error decoding token :  {str(err)}",
            )

    @property
    def get_current_user_sub(self):
        def gcu_sub(token: str = Depends(self.get_access_token)):
            payload = self.validate_token(token)
            sub = None
            if payload:
                sub = payload.get("sub")
            if sub is None:
                raise INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION
            return sub

        return gcu_sub

    def jwt_encode(self, to_encode: dict):
        encode_dict = jwt.encode(
            to_encode, self.__secret_key, algorithm=self.__algorithm
        )
        return encode_dict


class HttpBearerHandler(AuthHandler):
    def __init__(self, security: HTTPBearer, settings: ElrahSettings):
        super().__init__(settings=settings)
        self.__security = security

    @property
    def security(self):
        return self.__security

    @security.setter
    def security(self, security: HTTPBearer):
        self.__security = security

    @property
    def get_access_token(self):
        def get_httpbearer_token(
            credentials: HTTPAuthorizationCredentials = Depends(self.security),
        ):
            token = credentials.credentials
            self.validate_token(token=token)
            return token

        return get_httpbearer_token


class Oauth2PasswordBearerHandler(AuthHandler):
    def __init__(self, security: OAuth2PasswordBearer, settings: ElrahSettings):
        super().__init__(settings=settings)
        self.__security = security

    @property
    def security(self):
        return self.__security

    @security.setter
    def security(self, security: OAuth2PasswordBearer):
        self.__security = security

    @property
    def get_access_token(self):
        def get_oauth2passwordbearer_token(token: str = Depends(self.security)):
            self.validate_token(token)
            return token

        return get_oauth2passwordbearer_token
