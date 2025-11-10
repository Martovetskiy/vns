"""Use case для получения статистики пользователя по экзаменам"""
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.entity.exam_assignment import ExamAssignment, ExamAssignmentStatus


class UserStatisticsDTO:
    """DTO для статистики пользователя"""
    def __init__(
        self,
        user_id: int,
        total_assignments: int,
        completed_assignments: int,
        in_progress_assignments: int,
        pending_assignments: int,
        expired_assignments: int,
        average_score: Optional[float],
        assignments_details: List[Dict[str, Any]]
    ):
        self.user_id = user_id
        self.total_assignments = total_assignments
        self.completed_assignments = completed_assignments
        self.in_progress_assignments = in_progress_assignments
        self.pending_assignments = pending_assignments
        self.expired_assignments = expired_assignments
        self.average_score = average_score
        self.assignments_details = assignments_details


class GetUserStatisticsUseCase:
    """Use case для получения статистики пользователя"""

    def __init__(
        self,
        exam_assignment_repository: ExamAssignmentRepository,
        exam_session_repository: ExamSessionRepository,
        exam_variant_repository: ExamVariantRepository,
    ):
        self.exam_assignment_repository = exam_assignment_repository
        self.exam_session_repository = exam_session_repository
        self.exam_variant_repository = exam_variant_repository

    def __call__(self, user_id: int) -> UserStatisticsDTO:
        """
        Получить статистику пользователя по всем экзаменам

        Args:
            user_id: Telegram ID пользователя

        Returns:
            UserStatisticsDTO с детальной статистикой
        """
        # Получаем все назначения пользователя
        assignments = self.exam_assignment_repository.find_by_user_id(user_id)

        if not assignments:
            return UserStatisticsDTO(
                user_id=user_id,
                total_assignments=0,
                completed_assignments=0,
                in_progress_assignments=0,
                pending_assignments=0,
                expired_assignments=0,
                average_score=None,
                assignments_details=[]
            )

        # Подсчет статистики
        total = len(assignments)
        completed = sum(1 for a in assignments if a.status == ExamAssignmentStatus.COMPLETED)
        in_progress = sum(1 for a in assignments if a.status == ExamAssignmentStatus.IN_PROGRESS)
        pending = sum(1 for a in assignments if a.status == ExamAssignmentStatus.PENDING)
        expired = sum(1 for a in assignments if a.status == ExamAssignmentStatus.EXPIRED)

        # Средний балл по завершенным экзаменам
        completed_with_score = [a for a in assignments if a.status == ExamAssignmentStatus.COMPLETED and a.score is not None]
        average_score = None
        if completed_with_score:
            total_score = sum(a.score for a in completed_with_score if a.score is not None)
            total_max_score = sum(a.max_score for a in completed_with_score if a.max_score is not None)
            if total_max_score and total_max_score > 0:
                average_score = (float(total_score) / float(total_max_score)) * 100

        # Детали по каждому назначению
        assignments_details = []
        for assignment in sorted(assignments, key=lambda x: x.assigned_at, reverse=True):
            exam_variant = self.exam_variant_repository.find_by_id(assignment.exam_variant_id)

            # Получаем все сессии для этого назначения
            sessions = []
            if assignment.id:
                session = self.exam_session_repository.get_active_session_by_assignment(assignment.id)
                if session:
                    sessions.append(session)
                # Можно расширить для получения всех сессий, если нужна история попыток

            detail = {
                'assignment_id': assignment.id,
                'exam_name': exam_variant.name if exam_variant else 'Неизвестный экзамен',
                'exam_description': exam_variant.description if exam_variant else '',
                'status': assignment.status.value,
                'assigned_at': assignment.assigned_at,
                'deadline': assignment.deadline,
                'started_at': assignment.started_at,
                'completed_at': assignment.completed_at,
                'score': assignment.score,
                'max_score': assignment.max_score,
                'percentage': round((assignment.score / assignment.max_score * 100), 2) if assignment.score and assignment.max_score else None,
                'sessions_count': len(sessions),
            }
            assignments_details.append(detail)

        return UserStatisticsDTO(
            user_id=user_id,
            total_assignments=total,
            completed_assignments=completed,
            in_progress_assignments=in_progress,
            pending_assignments=pending,
            expired_assignments=expired,
            average_score=round(average_score, 2) if average_score else None,
            assignments_details=assignments_details
        )
"""Use case для получения статистики пользователя по экзаменам"""
from typing import List, Dict, Any, Optional

from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.entity.exam_assignment import ExamAssignmentStatus


class UserStatisticsDTO:
    """DTO для статистики пользователя"""
    def __init__(
        self,
        user_id: int,
        total_assignments: int,
        completed_assignments: int,
        in_progress_assignments: int,
        pending_assignments: int,
        expired_assignments: int,
        average_score: Optional[float],
        assignments_details: List[Dict[str, Any]]
    ):
        self.user_id = user_id
        self.total_assignments = total_assignments
        self.completed_assignments = completed_assignments
        self.in_progress_assignments = in_progress_assignments
        self.pending_assignments = pending_assignments
        self.expired_assignments = expired_assignments
        self.average_score = average_score
        self.assignments_details = assignments_details


class GetUserStatisticsUseCase:
    """Use case для получения статистики пользователя"""

    def __init__(
        self,
        exam_assignment_repository: ExamAssignmentRepository,
        exam_session_repository: ExamSessionRepository,
        exam_variant_repository: ExamVariantRepository,
    ):
        self.exam_assignment_repository = exam_assignment_repository
        self.exam_session_repository = exam_session_repository
        self.exam_variant_repository = exam_variant_repository

    def __call__(self, user_id: int) -> UserStatisticsDTO:
        """
        Получить статистику пользователя по всем экзаменам

        Args:
            user_id: Telegram ID пользователя

        Returns:
            UserStatisticsDTO с детальной статистикой
        """
        # Получаем все назначения пользователя
        assignments = self.exam_assignment_repository.find_by_user_id(user_id)

        if not assignments:
            return UserStatisticsDTO(
                user_id=user_id,
                total_assignments=0,
                completed_assignments=0,
                in_progress_assignments=0,
                pending_assignments=0,
                expired_assignments=0,
                average_score=None,
                assignments_details=[]
            )

        # Подсчет статистики
        total = len(assignments)
        completed = sum(1 for a in assignments if a.status == ExamAssignmentStatus.COMPLETED)
        in_progress = sum(1 for a in assignments if a.status == ExamAssignmentStatus.IN_PROGRESS)
        pending = sum(1 for a in assignments if a.status == ExamAssignmentStatus.PENDING)
        expired = sum(1 for a in assignments if a.status == ExamAssignmentStatus.EXPIRED)

        # Средний балл по завершенным экзаменам
        completed_with_score = [a for a in assignments if a.status == ExamAssignmentStatus.COMPLETED and a.score is not None]
        average_score = None
        if completed_with_score:
            total_score = sum(a.score for a in completed_with_score)
            total_max_score = sum(a.max_score for a in completed_with_score if a.max_score)
            if total_max_score > 0:
                average_score = (total_score / total_max_score) * 100

        # Детали по каждому назначению
        assignments_details = []
        for assignment in sorted(assignments, key=lambda x: x.assigned_at, reverse=True):
            exam_variant = self.exam_variant_repository.find_by_id(assignment.exam_variant_id)

            # Получаем все сессии для этого назначения
            sessions = []
            if assignment.id:
                session = self.exam_session_repository.get_active_session_by_assignment(assignment.id)
                if session:
                    sessions.append(session)
                # Можно расширить для получения всех сессий, если нужна история попыток

            detail = {
                'assignment_id': assignment.id,
                'exam_name': exam_variant.name if exam_variant else 'Неизвестный экзамен',
                'exam_description': exam_variant.description if exam_variant else '',
                'status': assignment.status.value,
                'assigned_at': assignment.assigned_at,
                'deadline': assignment.deadline,
                'started_at': assignment.started_at,
                'completed_at': assignment.completed_at,
                'score': assignment.score,
                'max_score': assignment.max_score,
                'percentage': round((assignment.score / assignment.max_score * 100), 2) if assignment.score and assignment.max_score else None,
                'sessions_count': len(sessions),
            }
            assignments_details.append(detail)

        return UserStatisticsDTO(
            user_id=user_id,
            total_assignments=total,
            completed_assignments=completed,
            in_progress_assignments=in_progress,
            pending_assignments=pending,
            expired_assignments=expired,
            average_score=round(average_score, 2) if average_score else None,
            assignments_details=assignments_details
        )

