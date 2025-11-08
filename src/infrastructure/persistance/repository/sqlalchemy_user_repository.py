from typing import Optional, List

from src.domain.entity.user import User, UserRole
from src.domain.repository.user_repository import UserRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import UserModel


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, database: Database):
        self._database = database

    def find_all(self) -> List[User]:
        with self._database.session_scope() as session:
            user_models = session.query(UserModel).all()
            return [self._to_entity(model) for model in user_models]

    def find_by_id(self, id_: int) -> Optional[User]:
        with self._database.session_scope() as session:
            user_model = session.query(UserModel).filter(UserModel.telegram_id == id_).first()
            if user_model is None:
                return None
            return self._to_entity(user_model)

    def add(self, entity: User) -> User:
        with self._database.session_scope() as session:
            user_model = self._to_model(entity)
            session.add(user_model)
            session.flush()
            return self._to_entity(user_model)

    def update(self, entity: User) -> User:
        with self._database.session_scope() as session:
            user_model = session.query(UserModel).filter(UserModel.telegram_id == entity.telegram_id).first()
            if user_model is None:
                raise ValueError(f"User with telegram_id {entity.telegram_id} not found")
            user_model = self._to_model(entity, user_model)
            session.flush()
            return self._to_entity(user_model)

    def delete_by_id(self, id_: int):
        with self._database.session_scope() as session:
            user_model = session.query(UserModel).filter(UserModel.telegram_id == id_).first()
            if user_model is None:
                raise ValueError(f"User with telegram_id {id_} not found")
            session.delete(user_model)
            session.flush()

    def update_name(self, telegram_id: int, name: str) -> User:
        with self._database.session_scope() as session:
            user_model = session.query(UserModel).filter(UserModel.telegram_id == telegram_id).first()
            if user_model is None:
                raise ValueError(f"User with telegram_id {telegram_id} not found")
            user_model.name = name
            session.flush()
            return self._to_entity(user_model)

    def update_role(self, telegram_id: int, new_role: UserRole) -> User:
        with self._database.session_scope() as session:
            user_model = session.query(UserModel).filter(UserModel.telegram_id == telegram_id).first()
            if user_model is None:
                raise ValueError(f"User with telegram_id {telegram_id} not found")
            user_model.role = new_role.value
            session.flush()
            return self._to_entity(user_model)

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        return User(
            telegram_id=model.telegram_id,
            name=model.name,
            role=UserRole(model.role),
            created_at=model.created_at,
            updated_at=model.updated_at,
            active_until=model.active_until
        )

    @staticmethod
    def _to_model(entity: User, model: Optional[UserModel] = None) -> UserModel:
        if model is None:
            model = UserModel()

        model.telegram_id = entity.telegram_id
        model.name = entity.name
        model.role = entity.role.value
        model.created_at = entity.created_at
        model.updated_at = entity.updated_at
        model.active_until = entity.active_until


        return model
