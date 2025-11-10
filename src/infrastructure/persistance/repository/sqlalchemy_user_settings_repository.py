from typing import Optional
from datetime import datetime, UTC

from src.domain.entity.user_settings import UserSettings
from src.domain.repository.user_settings_repository import UserSettingsRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import UserSettingsModel


class SQLAlchemyUserSettingsRepository(UserSettingsRepository):
    def __init__(self, database: Database):
        self._database = database

    def get_by_user_id(self, user_id: int) -> Optional[UserSettings]:
        with self._database.session_scope() as session:
            settings_model = session.query(UserSettingsModel).filter(
                UserSettingsModel.user_id == user_id
            ).first()
            if settings_model is None:
                return None
            return self._to_entity(settings_model)

    def save(self, settings: UserSettings) -> UserSettings:
        with self._database.session_scope() as session:
            settings_model = self._to_model(settings)
            session.add(settings_model)
            session.flush()
            return self._to_entity(settings_model)

    def update(self, settings: UserSettings) -> UserSettings:
        with self._database.session_scope() as session:
            settings_model = session.query(UserSettingsModel).filter(
                UserSettingsModel.user_id == settings.user_id
            ).first()
            if settings_model is None:
                raise ValueError(f"Settings for user {settings.user_id} not found")

            settings_model.learning_mode_enabled = settings.learning_mode_enabled
            settings_model.updated_at = datetime.now(UTC)
            session.flush()
            return self._to_entity(settings_model)

    def delete(self, user_id: int) -> None:
        with self._database.session_scope() as session:
            settings_model = session.query(UserSettingsModel).filter(
                UserSettingsModel.user_id == user_id
            ).first()
            if settings_model is None:
                raise ValueError(f"Settings for user {user_id} not found")
            session.delete(settings_model)
            session.flush()

    @staticmethod
    def _to_entity(model: UserSettingsModel) -> UserSettings:
        return UserSettings(
            user_id=model.user_id,
            learning_mode_enabled=model.learning_mode_enabled,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    @staticmethod
    def _to_model(entity: UserSettings, model: UserSettingsModel = None) -> UserSettingsModel:
        if model is None:
            model = UserSettingsModel()

        model.user_id = entity.user_id
        model.learning_mode_enabled = entity.learning_mode_enabled
        if entity.created_at:
            model.created_at = entity.created_at
        if entity.updated_at:
            model.updated_at = entity.updated_at

        return model

