"""Use case для получения текущей сессии экзамена"""
from typing import Optional

from src.domain.entity.exam_session import ExamSession
from src.domain.repository.exam_session_repository import ExamSessionRepository


class GetActiveExamSessionUseCase:
    """Получить активную сессию экзамена"""

    def __init__(self, exam_session_repository: ExamSessionRepository):
        self._exam_session_repository = exam_session_repository

    def __call__(self, exam_assignment_id: int) -> Optional[ExamSession]:
        """
        Получить активную сессию для назначения экзамена

        :param exam_assignment_id: ID назначения экзамена
        :return: Активная сессия или None
        """
        return self._exam_session_repository.get_active_session_by_assignment(exam_assignment_id)

