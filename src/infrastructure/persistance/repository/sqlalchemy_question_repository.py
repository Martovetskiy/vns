"""SQLAlchemy реализация репозитория для вопросов"""
from typing import Optional, List
from sqlalchemy import func
from src.domain.entity.question import Question
from src.domain.entity.answer import Answer
from src.domain.repository.question_repository import QuestionRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import QuestionModel, AnswerModel


class SQLAlchemyQuestionRepository(QuestionRepository):
    def __init__(self, database: Database):
        self._database = database

    def find_by_id(self, question_id: int) -> Optional[Question]:
        with self._database.session_scope() as session:
            question_model = session.query(QuestionModel).filter(
                QuestionModel.id == question_id
            ).first()
            if question_model is None:
                return None

            # Загружаем ответы для вопроса
            answer_models = session.query(AnswerModel).filter(
                AnswerModel.id_question == question_id
            ).all()

            return self._to_entity(question_model, answer_models)

    def find_by_theme_id(self, theme_id: int) -> List[Question]:
        with self._database.session_scope() as session:
            question_models = session.query(QuestionModel).filter(
                QuestionModel.id_theme == theme_id
            ).all()

            questions = []
            for question_model in question_models:
                answer_models = session.query(AnswerModel).filter(
                    AnswerModel.id_question == question_model.id
                ).all()
                questions.append(self._to_entity(question_model, answer_models))

            return questions

    def find_random_by_theme_id(self, theme_id: int, count: int) -> List[Question]:
        with self._database.session_scope() as session:
            # Получаем случайные вопросы
            question_models = session.query(QuestionModel).filter(
                QuestionModel.id_theme == theme_id
            ).order_by(func.random()).limit(count).all()

            questions = []
            for question_model in question_models:
                answer_models = session.query(AnswerModel).filter(
                    AnswerModel.id_question == question_model.id
                ).all()
                questions.append(self._to_entity(question_model, answer_models))

            return questions

    @staticmethod
    def _to_entity(question_model: QuestionModel, answer_models: List[AnswerModel]) -> Question:
        answers = [
            Answer(
                id=answer_model.id,
                id_question=answer_model.id_question,
                content=answer_model.content,
                is_correct=answer_model.is_correct
            )
            for answer_model in answer_models
        ]

        return Question(
            id=question_model.id,
            id_theme=question_model.id_theme,
            content=question_model.content,
            answers=answers
        )

