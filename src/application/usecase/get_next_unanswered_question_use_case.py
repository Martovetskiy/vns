"""Use case для получения следующего неотвеченного вопроса"""
import logging
from src.domain.repository.exam_session_repository import ExamSessionRepository

logger = logging.getLogger(__name__)


class GetNextUnansweredQuestionUseCase:
    """Получить номер следующего неотвеченного вопроса"""

    def __init__(self, exam_session_repository: ExamSessionRepository):
        self._exam_session_repository = exam_session_repository

    def __call__(self, session_id: int) -> int:
        """
        Получить номер следующего неотвеченного вопроса (0-based)

        :param session_id: ID сессии экзамена
        :return: Номер вопроса (0-based) или 0 если все вопросы отвечены
        """
        # Получаем количество отвеченных вопросов
        answered_count = self._exam_session_repository.get_answered_question_count(session_id)

        # Получаем все вопросы сессии
        session_questions = self._exam_session_repository.get_session_questions(session_id)

        # Получаем все ответы
        answers = self._exam_session_repository.get_all_session_answers(session_id)
        answered_question_ids = {answer.question_id for answer in answers}

        # Ищем первый неотвеченный вопрос
        for idx, session_question in enumerate(session_questions):
            if session_question.question_id not in answered_question_ids:
                logger.info(f"Next unanswered question for session {session_id}: {idx} (question_id={session_question.question_id})")
                return idx

        # Если все вопросы отвечены, возвращаем последний
        last_question = len(session_questions) - 1 if session_questions else 0
        logger.info(f"All questions answered for session {session_id}, returning last question: {last_question}")
        return last_question

