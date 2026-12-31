import random
import smtplib
from email.message import EmailMessage
from elrahapi.authentication.auth_handler import AuthHandler
from elrahapi.authentication.authentication_manager import AuthenticationManager
from elrahapi.authentication.authentication_namespace import OTP_EXPIRE_TIME
from elrahapi.authentication.authentication_router_provider import (
    AuthenticationRouterProvider,
)
from elrahapi.authentication.token import FullTempToken, TempToken, TokenType
from elrahapi.crud.crud_models import CrudModels
from elrahapi.database.session_manager import SessionManager
from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.router.route_additional_config import (
    AuthorizationConfig,
    ResponseModelConfig,
)
from elrahapi.router.route_config import RouteConfig
from elrahapi.router.router_namespace import USER_AUTH_CONFIG_ROUTES
from elrahapi.router.router_routes_name import DefaultRoutesName
from elrahapi.user.schemas import UserLoginRequestModel
from elrahapi.utility.types import ElrahSession
from redis import Redis
from fastapi import Depends, status


class OTPAuthManager(AuthenticationManager):

    def __init__(
        self,
        session_manager: SessionManager,
        authentication_models: CrudModels,
        redis: Redis,
        auth_handler: AuthHandler,
    ):
        super().__init__(
            session_manager=session_manager,
            authentication_models=authentication_models,
            auth_handler=auth_handler,
        )
        self.redis = redis

        if not self.auth_handler.settings.smtp_email:
            raise ValueError("Add value to smtp email in your .env !")
        else:
            self.smtp_email = self.auth_handler.settings.smtp_email

        if not self.auth_handler.settings.smtp_password:
            raise ValueError("Add value to smtp password in your .env !")
        else:
            self.smtp_password = (
                self.auth_handler.settings.smtp_password.get_secret_value()
            )

        if not self.auth_handler.settings.otp_expire_time:
            self.otp_expire_time = OTP_EXPIRE_TIME
        else:
            self.otp_expire_time = self.auth_handler.settings.otp_expire_time

    def generate_otp(self) -> str:
        otp = str(random.randint(100000, 999999))
        return otp

    def get_logout_user_sub(self, token: str):
        return super().get_sub_from_token(token=token)

    def validate_token(self, token: str):
        my_token = super().auth_handler.validate_token(token)
        sub = None
        if my_token is not None:
            sub = my_token.get("sub")
        blacklisted_token = self.redis.get(f"token:{sub}") if sub else None
        if blacklisted_token and token == blacklisted_token:
            raise_custom_http_exception(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalide"
            )
        return my_token

    def send_otp_mail(self, user_email: str, otp: str):
        msg = EmailMessage()
        msg["Subject"] = "CODE OTP"
        msg["To"] = user_email
        msg.set_content(f"Code OTP : {otp}")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(self.smtp_email, self.smtp_password)
            smtp.send_message(msg)


class OTPAuthRouterProvider(AuthenticationRouterProvider):
    def __init__(
        self,
        otp_authentication: OTPAuthManager,
        read_with_relations: bool = False,
        roles: list[str] | None = None,
        privileges: list[str] | None = None,
    ):
        self.__otp_authentication = otp_authentication
        super().__init__(
            authentication=otp_authentication,
            read_with_relations=read_with_relations,
            roles=roles,
            privileges=privileges,
        )

    @property
    def otp_authentication(self):
        return self.__otp_authentication

    @otp_authentication.setter
    def otp_authentication(self, otp_authentication):
        self.__otp_authentication = otp_authentication

    def get_auth_router(
        self,
        init_data: list[RouteConfig] = USER_AUTH_CONFIG_ROUTES,
        authorizations: list[AuthorizationConfig] | None = None,
        exclude_routes_name: list[DefaultRoutesName] | None = None,
        response_model_configs: list[ResponseModelConfig] | None = None,
    ):
        authentication_router = super().get_auth_router(
            init_data=init_data,
            authorizations=authorizations,
            exclude_routes_name=(
                exclude_routes_name + [DefaultRoutesName.LOGIN]
                if exclude_routes_name
                else [DefaultRoutesName.LOGIN]
            ),
            response_model_configs=response_model_configs,
        )

        @authentication_router.post("/login", response_model=FullTempToken)
        async def login(
            usermodel: UserLoginRequestModel,
            session: ElrahSession = Depends(
                self.authentication.session_manager.yield_session
            ),
        ):
            otp = self.otp_authentication.generate_otp()
            login_sub = usermodel.sub
            user = await self.authentication.authenticate_user(
                session=session, password=usermodel.password, sub=login_sub
            )
            sub = getattr(
                user, self.authentication.authentication_models.primary_key_name
            )
            key = f"otp:{sub}"
            self.otp_authentication.redis.set(
                key, otp, px=self.otp_authentication.otp_expire_time
            )
            user_email = getattr(user, "email")
            self.otp_authentication.send_otp_mail(otp=otp, user_email=user_email)
            full_temp_token_data = {
                "sub": str(sub),
                "email": user_email,
                "message": "OTP sended by email",
                "status": "pending_2fa",
            }
            full_temp_token = self.otp_authentication.create_token(
                data=full_temp_token_data, token_type=TokenType.FULL_TEMP_TOKEN
            )
            return full_temp_token

        return authentication_router
