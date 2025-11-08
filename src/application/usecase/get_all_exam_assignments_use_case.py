from typing import List

from src.domain.entity.exam_assignment import ExamAssignment
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository


class GetAllExamAssignmentsUseCase:
    def __init__(self, exam_assignment_repository: ExamAssignmentRepository):
        self._exam_assignment_repository = exam_assignment_repository

    def __call__(self) -> List[ExamAssignment]:
        """
        Получает все назначения экзаменов

        Returns:
            List[ExamAssignment]: Список всех назначений
        """
        return self._exam_assignment_repository.find_all()

