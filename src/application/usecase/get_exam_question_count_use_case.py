"""Use case для получения количества вопросов в сессии"""
from src.domain.repository.exam_session_repository import ExamSessionRepository


class GetExamQuestionCountUseCase:
    """Получить общее количество вопросов в экзамене"""

    def __init__(self, exam_session_repository: ExamSessionRepository):
        self._exam_session_repository = exam_session_repository

    def __call__(self, session_id: int) -> int:
        """
        Получить количество вопросов

        :param session_id: ID сессии экзамена
        :return: Количество вопросов
        """
        session_questions = self._exam_session_repository.get_session_questions(session_id)
        return len(session_questions)

