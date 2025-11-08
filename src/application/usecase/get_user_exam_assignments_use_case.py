from typing import List

from src.domain.entity.exam_assignment import ExamAssignment
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository


class GetUserExamAssignmentsUseCase:
    def __init__(self, exam_assignment_repository: ExamAssignmentRepository):
        self._exam_assignment_repository = exam_assignment_repository

    def __call__(self, user_id: int) -> List[ExamAssignment]:
        """
        Получает все назначения экзаменов для пользователя

        Args:
            user_id: Telegram ID пользователя

        Returns:
            List[ExamAssignment]: Список назначений
        """
        return self._exam_assignment_repository.find_by_user_id(user_id)

