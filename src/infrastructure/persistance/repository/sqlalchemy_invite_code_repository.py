from typing import Optional, List

from src.domain.entity.invite_code import InviteCode
from src.domain.entity.user import UserRole
from src.domain.repository.invite_code_repository import InviteCodeRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import InviteCodeModel


class SQLAlchemyInviteCodeRepository(InviteCodeRepository):
    def __init__(self, database: Database):
        self._database = database

    def find_by_code(self, code: str) -> Optional[InviteCode]:
        with self._database.session_scope() as session:
            code_model = session.query(InviteCodeModel).filter(InviteCodeModel.code == code).first()
            if code_model is None:
                return None
            return self._to_entity(code_model)

    def find_all(self) -> List[InviteCode]:
        with self._database.session_scope() as session:
            code_models = session.query(InviteCodeModel).all()
            return [self._to_entity(model) for model in code_models]

    def find_by_id(self, id_: int) -> Optional[InviteCode]:
        with self._database.session_scope() as session:
            code_model = session.query(InviteCodeModel).filter(InviteCodeModel.id == id_).first()
            if code_model is None:
                return None
            return self._to_entity(code_model)

    def add(self, entity: InviteCode) -> InviteCode:
        with self._database.session_scope() as session:
            code_model = self._to_model(entity)
            session.add(code_model)
            session.flush()
            session.refresh(code_model)
            return self._to_entity(code_model)

    def update(self, entity: InviteCode) -> InviteCode:
        with self._database.session_scope() as session:
            code_model = session.query(InviteCodeModel).filter(InviteCodeModel.id == entity.id).first()
            if code_model is None:
                raise ValueError(f"InviteCode with id {entity.id} not found")
            code_model = self._to_model(entity, code_model)
            session.flush()
            return self._to_entity(code_model)

    def delete_by_id(self, id_: int):
        with self._database.session_scope() as session:
            code_model = session.query(InviteCodeModel).filter(InviteCodeModel.id == id_).first()
            if code_model is None:
                raise ValueError(f"InviteCode with id {id_} not found")
            session.delete(code_model)
            session.flush()

    @staticmethod
    def _to_entity(model: InviteCodeModel) -> InviteCode:
        return InviteCode(
            id=model.id,
            code=model.code,
            user_role=UserRole(model.user_role),
            created_by_user_id=model.created_by_user_id,
            used_by_user_id=model.used_by_user_id,
            is_used=model.is_used,
            created_at=model.created_at,
            used_at=model.used_at
        )

    @staticmethod
    def _to_model(entity: InviteCode, model: Optional[InviteCodeModel] = None) -> InviteCodeModel:
        if model is None:
            model = InviteCodeModel()

        if entity.id != -1:
            model.id = entity.id
        model.code = entity.code
        model.user_role = entity.user_role.value
        model.created_by_user_id = entity.created_by_user_id
        model.used_by_user_id = entity.used_by_user_id
        model.is_used = entity.is_used
        model.created_at = entity.created_at
        model.used_at = entity.used_at

        return model

