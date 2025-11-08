"""Use case для ответа на вопрос экзамена"""
from datetime import datetime, UTC

from src.domain.entity.exam_session import ExamQuestionAnswer
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.question_repository import QuestionRepository


class AnswerExamQuestionUseCase:
    """Ответить на вопрос экзамена"""

    def __init__(
            self,
            exam_session_repository: ExamSessionRepository,
            question_repository: QuestionRepository
    ):
        self._exam_session_repository = exam_session_repository
        self._question_repository = question_repository

    def __call__(
            self,
            session_id: int,
            question_id: int,
            selected_answer_id: int,
            time_spent_seconds: int
    ) -> ExamQuestionAnswer:
        """
        Записать ответ на вопрос

        :param session_id: ID сессии экзамена
        :param question_id: ID вопроса
        :param selected_answer_id: ID выбранного ответа
        :param time_spent_seconds: Время, затраченное на вопрос (в секундах)
        :return: Записанный ответ
        """
        # Проверяем, что вопрос принадлежит сессии
        session_questions = self._exam_session_repository.get_session_questions(session_id)
        question_ids = [sq.question_id for sq in session_questions]

        if question_id not in question_ids:
            raise ValueError(f"Question {question_id} is not part of session {session_id}")

        # Проверяем, что на вопрос еще не ответили
        existing_answer = self._exam_session_repository.get_question_answer(session_id, question_id)
        if existing_answer is not None:
            raise ValueError(f"Question {question_id} has already been answered")

        # Получаем вопрос для проверки правильности
        question = self._question_repository.find_by_id(question_id)
        if question is None:
            raise ValueError(f"Question {question_id} not found")

        # Проверяем правильность ответа
        is_correct = False
        if question.answers:
            for answer in question.answers:
                if answer.id == selected_answer_id and answer.is_correct:
                    is_correct = True
                    break

        # Записываем ответ
        question_answer = ExamQuestionAnswer(
            exam_session_id=session_id,
            question_id=question_id,
            selected_answer_id=selected_answer_id,
            is_correct=is_correct,
            answered_at=datetime.now(UTC),
            time_spent_seconds=time_spent_seconds
        )

        return self._exam_session_repository.add_question_answer(question_answer)

