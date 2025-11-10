"""Use case для самостоятельного назначения экзамена работником"""
from datetime import datetime, timedelta, UTC

from src.domain.entity.exam_assignment import ExamAssignment, ExamAssignmentStatus
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.repository.user_repository import UserRepository
from src.domain.entity.user import UserRole


class SelfAssignExamUseCase:
    """Use case для самостоятельного назначения экзамена работником"""

    def __init__(
        self,
        exam_assignment_repository: ExamAssignmentRepository,
        exam_variant_repository: ExamVariantRepository,
        user_repository: UserRepository
    ):
        self._exam_assignment_repository = exam_assignment_repository
        self._exam_variant_repository = exam_variant_repository
        self._user_repository = user_repository

    def __call__(self, exam_variant_id: int, user_id: int) -> ExamAssignment:
        """
        Самостоятельное назначение экзамена работником

        Args:
            exam_variant_id: ID варианта экзамена
            user_id: Telegram ID работника

        Returns:
            ExamAssignment: Созданное назначение

        Raises:
            ValueError: Если экзамен или пользователь не найдены, или пользователь не работник
        """
        # Проверяем существование экзамена
        exam_variant = self._exam_variant_repository.find_by_id(exam_variant_id)
        if exam_variant is None:
            raise ValueError(f"Экзамен с ID {exam_variant_id} не найден")

        # Проверяем существование пользователя
        user = self._user_repository.find_by_id(user_id)
        if user is None:
            raise ValueError(f"Пользователь с ID {user_id} не найден")

        # Проверяем, что пользователь - работник
        if user.role != UserRole.EMPLOYEE:
            raise ValueError("Самостоятельное назначение доступно только работникам")

        # Создаем назначение
        now = datetime.now(UTC)

        # Для самоназначения устанавливаем бессрочный дедлайн (100 лет)
        deadline = now + timedelta(days=36500)

        assignment = ExamAssignment(
            id=None,  # Будет присвоен БД
            exam_variant_id=exam_variant_id,
            assigned_to_user_id=user_id,
            assigned_by_user_id=user_id,  # Пользователь назначает сам себе
            status=ExamAssignmentStatus.PENDING,
            assigned_at=now,
            deadline=deadline,
            started_at=None,
            completed_at=None,
            score=None,
            max_score=None
        )

        return self._exam_assignment_repository.add(assignment)

