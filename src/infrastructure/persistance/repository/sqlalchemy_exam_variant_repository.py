from typing import Optional, List

from src.domain.entity.exam import ExamVariant, ExamVariantTheme
from src.domain.entity.theme import Theme
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import ExamVariantModel, ExamVariantThemeModel, ThemeModel


class SQLAlchemyExamVariantRepository(ExamVariantRepository):
    def __init__(self, database: Database):
        self._database = database

    def find_all(self) -> List[ExamVariant]:
        with self._database.session_scope() as session:
            exam_models = session.query(ExamVariantModel).all()
            return [self._to_entity(model) for model in exam_models]

    def find_by_id(self, id_: int) -> Optional[ExamVariant]:
        with self._database.session_scope() as session:
            exam_model = session.query(ExamVariantModel).filter(ExamVariantModel.id == id_).first()
            if exam_model is None:
                return None
            return self._to_entity(exam_model)

    def find_by_id_with_themes(self, exam_variant_id: int) -> Optional[ExamVariant]:
        with self._database.session_scope() as session:
            exam_model = session.query(ExamVariantModel).filter(ExamVariantModel.id == exam_variant_id).first()
            if exam_model is None:
                return None

            # Получаем темы для экзамена
            theme_ids = session.query(ExamVariantThemeModel.theme_id).filter(
                ExamVariantThemeModel.exam_variant_id == exam_variant_id
            ).all()

            themes = []
            for (theme_id,) in theme_ids:
                theme_model = session.query(ThemeModel).filter(ThemeModel.id == theme_id).first()
                if theme_model:
                    themes.append(Theme(
                        id=theme_model.id,
                        name=theme_model.name,
                        description=theme_model.description
                    ))

            exam = self._to_entity(exam_model)
            exam.themes = themes
            return exam

    def add(self, entity: ExamVariant) -> ExamVariant:
        with self._database.session_scope() as session:
            exam_model = self._to_model(entity)
            session.add(exam_model)
            session.flush()
            session.refresh(exam_model)
            return self._to_entity(exam_model)

    def update(self, entity: ExamVariant) -> ExamVariant:
        with self._database.session_scope() as session:
            exam_model = session.query(ExamVariantModel).filter(ExamVariantModel.id == entity.id).first()
            if exam_model is None:
                raise ValueError(f"ExamVariant with id {entity.id} not found")
            exam_model.name = entity.name
            exam_model.description = entity.description
            exam_model.total_questions = entity.total_questions
            session.flush()
            return self._to_entity(exam_model)

    def delete_by_id(self, id_: int):
        with self._database.session_scope() as session:
            exam_model = session.query(ExamVariantModel).filter(ExamVariantModel.id == id_).first()
            if exam_model is None:
                raise ValueError(f"ExamVariant with id {id_} not found")

            # Удаляем связи с темами
            session.query(ExamVariantThemeModel).filter(
                ExamVariantThemeModel.exam_variant_id == id_
            ).delete()

            session.delete(exam_model)
            session.flush()

    def add_theme_to_exam(self, exam_variant_theme: ExamVariantTheme) -> ExamVariantTheme:
        with self._database.session_scope() as session:
            model = ExamVariantThemeModel(
                exam_variant_id=exam_variant_theme.exam_variant_id,
                theme_id=exam_variant_theme.theme_id
            )
            session.add(model)
            session.flush()
            session.refresh(model)
            return ExamVariantTheme(
                id=model.id,
                exam_variant_id=model.exam_variant_id,
                theme_id=model.theme_id
            )

    def get_themes_for_exam(self, exam_variant_id: int) -> List[int]:
        with self._database.session_scope() as session:
            theme_ids = session.query(ExamVariantThemeModel.theme_id).filter(
                ExamVariantThemeModel.exam_variant_id == exam_variant_id
            ).all()
            return [theme_id for (theme_id,) in theme_ids]

    @staticmethod
    def _to_entity(model: ExamVariantModel) -> ExamVariant:
        return ExamVariant(
            id=model.id,
            name=model.name,
            description=model.description,
            total_questions=model.total_questions,
            created_by_user_id=model.created_by_user_id
        )

    @staticmethod
    def _to_model(entity: ExamVariant) -> ExamVariantModel:
        return ExamVariantModel(
            name=entity.name,
            description=entity.description,
            total_questions=entity.total_questions,
            created_by_user_id=entity.created_by_user_id
        )

