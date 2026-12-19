from pydantic import field_validator
from pydantic_settings import BaseSettings
from pydantic import SecretStr

class ElrahSettings(BaseSettings):
    project_name: str
    database: str
    environment: str = "development"
    host: str
    database_username: str
    database_password: SecretStr
    database_connector: str
    database_name: str
    database_async_connector: str
    database_server: str
    is_async_env: bool | None
    user_max_attempt_login: int | None
    access_token_expiration: int | None
    refresh_token_expiration: int | None
    temp_token_expiration: int | None
    otp_expire_time: int | None
    smtp_email: str | None
    smtp_password: SecretStr | None
    secret_key: SecretStr
    algorithm: str
    seeders_logs: str = "seeders.log"
    issuer: str
    audience: str
    redis_url: str | None

    @property
    def debug(self) -> bool:
        return self.environment == "development"

    @field_validator(
        "user_max_attempt_login",
        "access_token_expiration",
        "refresh_token_expiration",
        "temp_token_expiration",
        "otp_expire_time",
        mode="before",
    )
    @classmethod
    def set_empty_string_to_none(cls, v):
        if v == "":
            return None
        return v
