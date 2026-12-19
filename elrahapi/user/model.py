from argon2 import PasswordHasher
from argon2 import exceptions as Ex
from elrahapi.authentication.authentication_manager import AuthenticationManager
from elrahapi.exception.auth_exception import (
    INSUFICIENT_PERMISSIONS_CUSTOM_HTTP_EXCEPTION,
)
from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.utility.models import AdditionalModelFields
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, validates

from fastapi import status


class UserModel(AdditionalModelFields):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    password: Mapped[str] = mapped_column(String(1024))
    lastname: Mapped[str] = mapped_column(String(100))
    firstname: Mapped[str] = mapped_column(String(150))
    is_active: Mapped[bool] = mapped_column(default=True)
    attempt_login: Mapped[int] = mapped_column(default=0)

    @validates("password")
    def validate_password(self, key, password):
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        try:
            return self.PasswordHasher.hash(password)
        except Exception as e:
            detail = f"Error while setting password: {e}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=detail,
            )

    MAX_ATTEMPT_LOGIN = None
    PasswordHasher = PasswordHasher()

    def build_access_token_data(self, authentication: AuthenticationManager):
        pk_name = authentication.authentication_models.primary_key_name
        user_roles = getattr(self, "user_roles")
        data = {
            "sub": str(getattr(self, pk_name)),
            "roles": [
                user_role.role.name
                for user_role in user_roles
                if user_role.is_active and user_role.role.is_active
            ],
        }
        return data

    def build_refresh_token_data(self, authentication: AuthenticationManager):
        pk_name = authentication.authentication_models.primary_key_name
        data = {
            "sub": str(getattr(self, pk_name)),
        }
        return data

    def build_temp_token_data(self, authentication: AuthenticationManager):
        pk_name = authentication.authentication_models.primary_key_name
        data = {
            "sub": str(getattr(self, pk_name)),
        }
        return data

    def try_login(self, is_success: bool):
        if is_success:
            self.attempt_login = 0
        else:
            self.attempt_login += 1
        if self.MAX_ATTEMPT_LOGIN and self.attempt_login >= self.MAX_ATTEMPT_LOGIN:
            self.is_active = False

    def change_user_state(self):
        self.is_active = not self.is_active

    def check_password(self, password: str) -> bool:
        try:
            self.PasswordHasher.verify(self.password, password)
            return True
        except Ex.VerifyMismatchError:
            return False
        except Ex.InvalidHashError:
            self.password = self.password
            return self.check_password(password)

    def has_role(self, role_name: str):
        user_roles = getattr(self, "user_roles")
        for user_role in user_roles:
            role = user_role.role
            if (
                user_role.is_active
                and role.is_active
                and not role.is_deleted
                and not user_role.is_deleted
                and role.name == role_name.upper()
            ):
                return True
        else:
            raise INSUFICIENT_PERMISSIONS_CUSTOM_HTTP_EXCEPTION

    def has_permission(self, privilege_name: str):
        user_privileges = getattr(self, "user_privileges")
        for user_privilege in user_privileges:
            privilege = user_privilege.privilege
            if (
                user_privilege.is_active
                and not user_privilege.is_deleted
                and privilege.is_active
                and privilege.name == privilege_name.upper()
                and not privilege.is_deleted
            ):
                return True
        else:
            return False

    def has_privilege(self, privilege_name: str):
        user_roles = getattr(self, "user_roles")
        for user_role in user_roles:
            if user_role.is_active and not user_role.is_deleted:
                for user_privilege in user_role.role.role_privileges:
                    privilege = user_privilege.privilege
                    if (
                        privilege.name == privilege_name.upper()
                        and privilege.is_active
                        and not privilege.is_deleted
                        and user_privilege.is_active
                        and not user_privilege.is_deleted
                    ):
                        return True
        if self.has_permission(privilege_name=privilege_name):
            return True
        else:
            raise INSUFICIENT_PERMISSIONS_CUSTOM_HTTP_EXCEPTION
