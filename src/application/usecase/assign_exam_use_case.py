from datetime import datetime, timedelta, UTC
from typing import Optional

from src.domain.entity.exam_assignment import ExamAssignment, ExamAssignmentStatus
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.repository.user_repository import UserRepository
from src.domain.entity.user import UserRole


class AssignExamUseCase:
    def __init__(
        self,
        exam_assignment_repository: ExamAssignmentRepository,
        exam_variant_repository: ExamVariantRepository,
        user_repository: UserRepository
    ):
        self._exam_assignment_repository = exam_assignment_repository
        self._exam_variant_repository = exam_variant_repository
        self._user_repository = user_repository

    def __call__(
        self,
        exam_variant_id: int,
        assigned_to_user_id: int,
        assigned_by_user_id: int,
        deadline_days: Optional[int] = 7
    ) -> ExamAssignment:
        """
        Назначает экзамен пользователю

        Args:
            exam_variant_id: ID варианта экзамена
            assigned_to_user_id: Telegram ID пользователя, которому назначается экзамен
            assigned_by_user_id: Telegram ID администратора, назначающего экзамен
            deadline_days: Количество дней до дедлайна (по умолчанию 7, None для бессрочного)

        Returns:
            ExamAssignment: Созданное назначение

        Raises:
            ValueError: Если экзамен или пользователь не найдены
        """
        # Проверяем существование экзамена
        exam_variant = self._exam_variant_repository.find_by_id(exam_variant_id)
        if exam_variant is None:
            raise ValueError(f"Экзамен с ID {exam_variant_id} не найден")

        # Проверяем существование пользователя
        user = self._user_repository.find_by_id(assigned_to_user_id)
        if user is None:
            raise ValueError(f"Пользователь с ID {assigned_to_user_id} не найден")

        # Проверяем, что пользователь - кандидат или работник
        if user.role not in [UserRole.CANDIDATE, UserRole.EMPLOYEE]:
            raise ValueError("Экзамены можно назначать только кандидатам и работникам")

        # Создаем назначение
        now = datetime.now(UTC)

        # Если deadline_days=None, устанавливаем дедлайн на 100 лет вперед (практически бессрочно)
        if deadline_days is None:
            deadline = now + timedelta(days=36500)  # 100 лет
        else:
            deadline = now + timedelta(days=deadline_days)

        assignment = ExamAssignment(
            id=None,  # Будет присвоен БД
            exam_variant_id=exam_variant_id,
            assigned_to_user_id=assigned_to_user_id,
            assigned_by_user_id=assigned_by_user_id,
            status=ExamAssignmentStatus.PENDING,
            assigned_at=now,
            deadline=deadline,
            started_at=None,
            completed_at=None,
            score=None,
            max_score=None
        )

        return self._exam_assignment_repository.add(assignment)

