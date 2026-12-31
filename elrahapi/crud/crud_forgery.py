from datetime import datetime
from typing import Any

from elrahapi.crud.bulk_models import BulkDeleteModel
from elrahapi.crud.crud_models import CrudModels
from elrahapi.database.session_manager import SessionManager
from elrahapi.exception.custom_http_exception import CustomHttpException
from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.utility.schemas import CountModel
from elrahapi.utility.types import ElrahSession
from elrahapi.utility.utils import (
    apply_filters,
    exec_stmt,
    map_list_to_sqlalchemy_list,
    update_entity,
)
from pydantic import BaseModel
from sqlalchemy import delete, func, select, update

from fastapi import status


class CrudForgery:
    def __init__(self, crud_models: CrudModels, session_manager: SessionManager):
        self.session_manager = session_manager
        self.crud_models = crud_models
        self.entity_name = crud_models.entity_name
        self.ReadPydanticModel = crud_models.read_model
        self.FullReadPydanticModel = crud_models.full_read_model
        self.SQLAlchemyModel = crud_models.sqlalchemy_model
        self.CreatePydanticModel = crud_models.create_model
        self.UpdatePydanticModel = crud_models.update_model
        self.PatchPydanticModel = crud_models.patch_model
        self.primary_key_name = crud_models.primary_key_name

    async def bulk_create(
        self, session: ElrahSession, create_obj_list: list[BaseModel]
    ):
        try:
            if self.CreatePydanticModel is None:
                raise ValueError(
                    f"{self.entity_name} has not create pydantic model set"
                )
            create_list = map_list_to_sqlalchemy_list(
                obj_list=create_obj_list,
                obj_sqlalchemy_class=self.SQLAlchemyModel,
                obj_pydantic_class=self.CreatePydanticModel,
            )
            if len(create_list) != len(create_obj_list):
                raise ValueError(
                    f"Invalid {self.entity_name}s  object for bulk creation"
                )
            session.add_all(create_list)
            await self.session_manager.commit_session(session)
            for create_obj in create_list:
                await self.session_manager.refresh_object(
                    session=session, object=create_obj
                )
            return create_list
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while bulk creating {self.entity_name} , details : {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_400_BAD_REQUEST, detail=detail
            )

    async def create(self, session: ElrahSession, create_obj: type[BaseModel]):
        try:
            if not self.CreatePydanticModel:
                raise ValueError(f"Set pydantic create model for {self.entity_name}")
            if not isinstance(create_obj, self.CreatePydanticModel):
                raise ValueError(f"Invalid {self.entity_name} object for creation")
            dict_obj = create_obj.model_dump()
            new_obj = self.SQLAlchemyModel(**dict_obj)
            session.add(new_obj)
            await self.session_manager.commit_and_refresh_object(
                session=session,
                object=new_obj,
            )
            return new_obj
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = (
                f"Error occurred while creating {self.entity_name} , details : {str(e)}"
            )
            raise_custom_http_exception(
                status_code=status.HTTP_400_BAD_REQUEST, detail=detail
            )

    async def get_total_count(
        self, session: ElrahSession, conditions: list = []
    ) -> int:

        stmt = select(func.count()).select_from(self.SQLAlchemyModel).where(*conditions)
        result: int = await exec_stmt(
            session=session,
            stmt=stmt,
            with_scalar=True,
        )
        return result

    async def get_daily_total_count(
        self, session: ElrahSession, conditions: list
    ) -> int:
        filtres: list = [c for c in conditions]
        date_created = getattr(self.SQLAlchemyModel, "date_created")
        filtres.append(func.date(date_created) == func.current_date())
        stmt = select(func.count()).select_from(self.SQLAlchemyModel).where(*filtres)
        result: int = await exec_stmt(
            session=session,
            stmt=stmt,
            with_scalar=True,
        )
        return result

    async def get_seven_previous_day_total_count(
        self, session: ElrahSession, conditions: list
    ) -> int:
        filtres: list = [c for c in conditions]
        date_created = getattr(self.SQLAlchemyModel, "date_created")
        filtres.append((func.date(date_created) >= func.current_date() - 7))
        stmt = select(func.count()).select_from(self.SQLAlchemyModel).where(*filtres)
        result: int = await exec_stmt(
            session=session,
            stmt=stmt,
            with_scalar=True,
        )
        return result

    async def get_monthly_total_count(
        self, session: ElrahSession, conditions: list
    ) -> int:
        filtres: list = [c for c in conditions]
        date_created = getattr(self.SQLAlchemyModel, "date_created")
        filtres.append(
            func.extract("month", func.date(date_created))
            == func.extract("month", func.current_date()),
        )
        stmt = select(func.count()).select_from(self.SQLAlchemyModel).where(*filtres)
        result = await exec_stmt(
            session=session,
            stmt=stmt,
            with_scalar=True,
        )
        return result

    async def count(
        self, session: ElrahSession, with_deleted: bool | None = None
    ) -> CountModel:
        try:
            base_conditions = []
            is_deleted = getattr(self.SQLAlchemyModel, "is_deleted")
            if not with_deleted:
                base_conditions.append(is_deleted == False)
            total_count = await self.get_total_count(
                session=session, conditions=base_conditions
            )
            daily_total_count = await self.get_daily_total_count(
                session=session, conditions=base_conditions
            )
            seven_previous_day_total_count = (
                await self.get_seven_previous_day_total_count(
                    session=session, conditions=base_conditions
                )
            )
            monthly_total_count = await self.get_monthly_total_count(
                session=session, conditions=base_conditions
            )
            return CountModel(
                total_count=total_count,
                daily_total_count=daily_total_count,
                seven_previous_day_total_count=seven_previous_day_total_count,
                monthly_total_count=monthly_total_count,
            )
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while counting {self.entity_name}s , details : {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def read_all(
        self,
        filters: dict[str, Any],
        session: ElrahSession,
        skip: int | None = 0,
        limit: int | None = None,
    ):
        try:
            stmt = select(self.SQLAlchemyModel)
            stmt = apply_filters(
                crud_models=self.crud_models, stmt=stmt, filters=filters
            )
            stmt = stmt.offset(skip).limit(limit)
            results = await exec_stmt(
                stmt=stmt,
                session=session,
                with_scalars=True,
            )
            if results:
                return results.all()
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while reading all {self.entity_name}s , details : {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def read_one(
        self, session: ElrahSession, pk: Any, with_deleted: bool = False
    ):
        try:
            pk_attr = self.crud_models.get_pk()
            conditions = [pk_attr == pk]
            is_deleted = getattr(self.SQLAlchemyModel, "is_deleted")
            if not with_deleted:
                conditions.append(is_deleted == False)
            stmt = select(self.SQLAlchemyModel).where(*conditions)
            result = await exec_stmt(
                session=session,
                stmt=stmt,
            )
            read_obj = None
            read_obj = result.scalar_one_or_none()
            if read_obj is None:
                detail = (
                    f"{self.entity_name} with {self.primary_key_name} {pk} not found"
                )
                raise_custom_http_exception(
                    status_code=status.HTTP_404_NOT_FOUND, detail=detail
                )
            return read_obj
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while reading {self.entity_name} with {self.primary_key_name} {pk} , details : {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def update(
        self,
        session: ElrahSession,
        pk: Any,
        update_obj: BaseModel,
        is_full_update: bool,
    ):
        valide_update = (
            self.UpdatePydanticModel
            and isinstance(update_obj, self.UpdatePydanticModel)
            and is_full_update
        )
        valide_patch = (
            self.PatchPydanticModel
            and isinstance(update_obj, self.PatchPydanticModel)
            and not is_full_update
        )
        if not valide_update and not valide_patch:
            detail = f"Invalid {self.entity_name}  object for update"
            raise_custom_http_exception(
                status_code=status.HTTP_400_BAD_REQUEST, detail=detail
            )
        try:
            existing_obj = await self.read_one(pk=pk, session=session)
            existing_obj = update_entity(
                existing_entity=existing_obj, update_entity=update_obj
            )
            await self.session_manager.commit_and_refresh_object(
                session=session,
                object=existing_obj,
            )
            return existing_obj
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while updating {self.entity_name} with {self.primary_key_name} {pk} , details : {str(e)}"
            raise_custom_http_exception(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

    async def bulk_delete(self, session: ElrahSession, pk_list: BulkDeleteModel):
        try:
            pk_attr = self.crud_models.get_pk()
            delete_list = pk_list.delete_list
            if delete_list and pk_attr:
                stmt = delete(self.SQLAlchemyModel).where(pk_attr.in_(delete_list))
                await self.session_manager.execute_session(session=session, stmt=stmt)
                await self.session_manager.commit_session(session)
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while bulk deleting {self.entity_name}s , details : {str(e)}"
            raise_custom_http_exception(status.HTTP_500_INTERNAL_SERVER_ERROR, detail)

    async def delete(self, session: ElrahSession, pk: Any):
        try:
            existing_obj = await self.read_one(pk=pk, session=session)
            await self.session_manager.delete_object_and_commit(
                session=session,
                object=existing_obj,
            )
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while deleting {self.entity_name} with {self.primary_key_name} {pk} , details : {str(e)}"
            raise_custom_http_exception(status.HTTP_500_INTERNAL_SERVER_ERROR, detail)

    async def soft_delete(self, session: ElrahSession, pk: Any):
        try:
            existing_obj = await self.read_one(pk=pk, session=session)
            setattr(existing_obj, "is_deleted", True)
            setattr(existing_obj, "date_deleted", datetime.now())
            await self.session_manager.commit_and_refresh_object(
                session=session,
                object=existing_obj,
            )
        except CustomHttpException as che:
            await self.session_manager.rollback_session(session=session)
            raise che
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while soft deleting {self.entity_name} with {self.primary_key_name} {pk} , details : {str(e)}"
            raise_custom_http_exception(status.HTTP_500_INTERNAL_SERVER_ERROR, detail)

    async def bulk_soft_delete(self, session: ElrahSession, pk_list: BulkDeleteModel):
        try:
            pk_attr = self.crud_models.get_pk()
            delete_list = pk_list.delete_list
            if pk_attr and delete_list:
                stmt = (
                    update(self.SQLAlchemyModel)
                    .where(pk_attr.in_(delete_list))
                    .values(is_deleted=True, date_deleted=datetime.now())
                )
                await self.session_manager.execute_session(session=session, stmt=stmt)
                await self.session_manager.commit_session(session=session)
        except Exception as e:
            await self.session_manager.rollback_session(session=session)
            detail = f"Error occurred while bulk soft deleting {self.entity_name}s , details : {str(e)}"
            raise_custom_http_exception(status.HTTP_500_INTERNAL_SERVER_ERROR, detail)
