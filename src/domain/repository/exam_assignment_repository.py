from abc import abstractmethod, ABCMeta
from typing import List, Optional

from src.domain.entity.exam_assignment import ExamAssignment
from src.domain.repository.base_repository import BaseRepository


class ExamAssignmentRepository(BaseRepository[int, ExamAssignment], metaclass=ABCMeta):
    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[ExamAssignment]:
        """Находит все назначения для конкретного пользователя"""
        pass

    @abstractmethod
    def find_by_exam_variant_id(self, exam_variant_id: int) -> List[ExamAssignment]:
        """Находит все назначения для конкретного экзамена"""
        pass

    @abstractmethod
    def find_by_assigned_by_user_id(self, assigned_by_user_id: int) -> List[ExamAssignment]:
        """Находит все назначения, созданные конкретным администратором"""
        pass

    @abstractmethod
    def update_status(self, assignment_id: int, new_status: str) -> ExamAssignment:
        """Обновляет статус назначения"""
        pass

