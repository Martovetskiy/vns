from typing import Optional

from src.domain.entity.exam_assignment import ExamAssignment
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository


class GetExamAssignmentByIdUseCase:
    def __init__(self, exam_assignment_repository: ExamAssignmentRepository):
        self._exam_assignment_repository = exam_assignment_repository

    def __call__(self, assignment_id: int) -> Optional[ExamAssignment]:
        """
        Получает назначение экзамена по ID

        Args:
            assignment_id: ID назначения

        Returns:
            Optional[ExamAssignment]: Назначение или None, если не найдено
        """
        return self._exam_assignment_repository.find_by_id(assignment_id)

