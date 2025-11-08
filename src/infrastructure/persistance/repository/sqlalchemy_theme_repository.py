from typing import Optional, List

from src.domain.entity.theme import Theme
from src.domain.repository.theme_repository import ThemeRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import ThemeModel, QuestionModel


class SQLAlchemyThemeRepository(ThemeRepository):
    def __init__(self, database: Database):
        self._database = database

    def find_all(self) -> List[Theme]:
        with self._database.session_scope() as session:
            theme_models = session.query(ThemeModel).all()
            return [self._to_entity(model) for model in theme_models]

    def find_by_id(self, id_: int) -> Optional[Theme]:
        with self._database.session_scope() as session:
            theme_model = session.query(ThemeModel).filter(ThemeModel.id == id_).first()
            if theme_model is None:
                return None
            return self._to_entity(theme_model)

    def add(self, entity: Theme) -> Theme:
        with self._database.session_scope() as session:
            theme_model = self._to_model(entity)
            session.add(theme_model)
            session.flush()
            session.refresh(theme_model)
            return self._to_entity(theme_model)

    def update(self, entity: Theme) -> Theme:
        with self._database.session_scope() as session:
            theme_model = session.query(ThemeModel).filter(ThemeModel.id == entity.id).first()
            if theme_model is None:
                raise ValueError(f"Theme with id {entity.id} not found")
            theme_model.name = entity.name
            theme_model.description = entity.description
            session.flush()
            return self._to_entity(theme_model)

    def delete_by_id(self, id_: int):
        with self._database.session_scope() as session:
            theme_model = session.query(ThemeModel).filter(ThemeModel.id == id_).first()
            if theme_model is None:
                raise ValueError(f"Theme with id {id_} not found")
            session.delete(theme_model)
            session.flush()

    def count_questions_by_theme_id(self, theme_id: int) -> int:
        with self._database.session_scope() as session:
            count = session.query(QuestionModel).filter(QuestionModel.id_theme == theme_id).count()
            return count

    @staticmethod
    def _to_entity(model: ThemeModel) -> Theme:
        return Theme(
            id=model.id,
            name=model.name,
            description=model.description
        )

    @staticmethod
    def _to_model(entity: Theme, existing_model: ThemeModel = None) -> ThemeModel:
        if existing_model:
            existing_model.name = entity.name
            existing_model.description = entity.description
            return existing_model

        return ThemeModel(
            name=entity.name,
            description=entity.description
        )

