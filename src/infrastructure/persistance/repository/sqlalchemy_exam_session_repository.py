"""SQLAlchemy реализация репозитория для сессий экзаменов"""
from typing import Optional, List
from src.domain.entity.exam_session import (
    ExamSession, ExamSessionQuestion, ExamQuestionAnswer,
    ExamSessionStatus
)
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import (
    ExamSessionModel, ExamSessionQuestionModel, ExamQuestionAnswerModel
)


class SQLAlchemyExamSessionRepository(ExamSessionRepository):
    def __init__(self, database: Database):
        self._database = database

    def create_session(self, session: ExamSession) -> ExamSession:
        with self._database.session_scope() as db_session:
            model = ExamSessionModel(
                exam_assignment_id=session.exam_assignment_id,
                user_id=session.user_id,
                status=session.status.value,
                started_at=session.started_at,
                completed_at=session.completed_at,
                total_score=session.total_score,
                max_possible_score=session.max_possible_score
            )
            db_session.add(model)
            db_session.flush()
            db_session.refresh(model)
            return self._session_model_to_entity(model)

    def get_session_by_id(self, session_id: int) -> Optional[ExamSession]:
        with self._database.session_scope() as db_session:
            model = db_session.query(ExamSessionModel).filter(
                ExamSessionModel.id == session_id
            ).first()
            if model is None:
                return None
            return self._session_model_to_entity(model)

    def get_active_session_by_assignment(self, exam_assignment_id: int) -> Optional[ExamSession]:
        with self._database.session_scope() as db_session:
            model = db_session.query(ExamSessionModel).filter(
                ExamSessionModel.exam_assignment_id == exam_assignment_id,
                ExamSessionModel.status == ExamSessionStatus.ACTIVE.value
            ).first()
            if model is None:
                return None
            return self._session_model_to_entity(model)

    def update_session(self, session: ExamSession) -> ExamSession:
        with self._database.session_scope() as db_session:
            model = db_session.query(ExamSessionModel).filter(
                ExamSessionModel.id == session.id
            ).first()
            if model is None:
                raise ValueError(f"ExamSession with id {session.id} not found")

            model.status = session.status.value
            model.completed_at = session.completed_at
            model.total_score = session.total_score
            model.max_possible_score = session.max_possible_score

            db_session.flush()
            db_session.refresh(model)
            return self._session_model_to_entity(model)

    def add_session_question(self, question: ExamSessionQuestion) -> ExamSessionQuestion:
        with self._database.session_scope() as db_session:
            model = ExamSessionQuestionModel(
                exam_session_id=question.exam_session_id,
                question_id=question.question_id,
                question_order=question.question_order,
                shown_at=question.shown_at
            )
            db_session.add(model)
            db_session.flush()
            db_session.refresh(model)
            return self._session_question_model_to_entity(model)

    def get_session_questions(self, session_id: int) -> List[ExamSessionQuestion]:
        with self._database.session_scope() as db_session:
            models = db_session.query(ExamSessionQuestionModel).filter(
                ExamSessionQuestionModel.exam_session_id == session_id
            ).order_by(ExamSessionQuestionModel.question_order).all()
            return [self._session_question_model_to_entity(m) for m in models]

    def add_question_answer(self, answer: ExamQuestionAnswer) -> ExamQuestionAnswer:
        with self._database.session_scope() as db_session:
            model = ExamQuestionAnswerModel(
                exam_session_id=answer.exam_session_id,
                question_id=answer.question_id,
                selected_answer_id=answer.selected_answer_id,
                is_correct=answer.is_correct,
                answered_at=answer.answered_at,
                time_spent_seconds=answer.time_spent_seconds
            )
            db_session.add(model)
            db_session.flush()
            db_session.refresh(model)
            return self._question_answer_model_to_entity(model)

    def get_question_answer(self, session_id: int, question_id: int) -> Optional[ExamQuestionAnswer]:
        with self._database.session_scope() as db_session:
            model = db_session.query(ExamQuestionAnswerModel).filter(
                ExamQuestionAnswerModel.exam_session_id == session_id,
                ExamQuestionAnswerModel.question_id == question_id
            ).first()
            if model is None:
                return None
            return self._question_answer_model_to_entity(model)

    def get_all_session_answers(self, session_id: int) -> List[ExamQuestionAnswer]:
        with self._database.session_scope() as db_session:
            models = db_session.query(ExamQuestionAnswerModel).filter(
                ExamQuestionAnswerModel.exam_session_id == session_id
            ).all()
            return [self._question_answer_model_to_entity(m) for m in models]

    def get_answered_question_count(self, session_id: int) -> int:
        with self._database.session_scope() as db_session:
            count = db_session.query(ExamQuestionAnswerModel).filter(
                ExamQuestionAnswerModel.exam_session_id == session_id
            ).count()
            return count

    @staticmethod
    def _session_model_to_entity(model: ExamSessionModel) -> ExamSession:
        return ExamSession(
            id=model.id,
            exam_assignment_id=model.exam_assignment_id,
            user_id=model.user_id,
            status=ExamSessionStatus(model.status),
            started_at=model.started_at,
            completed_at=model.completed_at,
            total_score=model.total_score,
            max_possible_score=model.max_possible_score
        )

    @staticmethod
    def _session_question_model_to_entity(model: ExamSessionQuestionModel) -> ExamSessionQuestion:
        return ExamSessionQuestion(
            id=model.id,
            exam_session_id=model.exam_session_id,
            question_id=model.question_id,
            question_order=model.question_order,
            shown_at=model.shown_at
        )

    @staticmethod
    def _question_answer_model_to_entity(model: ExamQuestionAnswerModel) -> ExamQuestionAnswer:
        return ExamQuestionAnswer(
            id=model.id,
            exam_session_id=model.exam_session_id,
            question_id=model.question_id,
            selected_answer_id=model.selected_answer_id,
            is_correct=model.is_correct,
            answered_at=model.answered_at,
            time_spent_seconds=model.time_spent_seconds
        )

