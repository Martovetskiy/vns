"""Use case для получения текущего вопроса в экзамене"""
import logging
from typing import Optional, Tuple
from src.domain.entity.question import Question
from src.domain.entity.exam_session import ExamSessionQuestion
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.question_repository import QuestionRepository

logger = logging.getLogger(__name__)


class GetCurrentExamQuestionUseCase:
    """Получить текущий вопрос экзамена"""

    def __init__(
            self,
            exam_session_repository: ExamSessionRepository,
            question_repository: QuestionRepository
    ):
        self._exam_session_repository = exam_session_repository
        self._question_repository = question_repository

    def __call__(self, session_id: int, question_number: int) -> Optional[Tuple[Question, ExamSessionQuestion]]:
        """
        Получить вопрос по номеру

        :param session_id: ID сессии экзамена
        :param question_number: Номер вопроса (0-based)
        :return: Кортеж (вопрос, метаданные вопроса в сессии) или None
        """
        logger.info(f"Getting question {question_number} for session {session_id}")
        # Получаем все вопросы сессии
        session_questions = self._exam_session_repository.get_session_questions(session_id)
        logger.info(f"Found {len(session_questions)} questions in session")

        if question_number < 0 or question_number >= len(session_questions):
            logger.error(f"Question number {question_number} out of range (0-{len(session_questions)-1})")
            return None

        session_question = session_questions[question_number]
        logger.info(f"Session question: id={session_question.id}, question_id={session_question.question_id}")

        # Получаем сам вопрос
        question = self._question_repository.find_by_id(session_question.question_id)
        if question is None:
            logger.error(f"Question with id {session_question.question_id} not found in database")
            return None

        logger.info(f"Found question: id={question.id}, content length={len(question.content)}")

        return question, session_question

