"""Use case для завершения экзамена"""
from datetime import datetime, UTC

from src.domain.entity.exam_session import ExamSessionStatus
from src.domain.entity.exam_assignment import ExamAssignmentStatus
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository


class CompleteExamUseCase:
    """Завершить экзамен и подсчитать результаты"""

    def __init__(
            self,
            exam_session_repository: ExamSessionRepository,
            exam_assignment_repository: ExamAssignmentRepository
    ):
        self._exam_session_repository = exam_session_repository
        self._exam_assignment_repository = exam_assignment_repository

    def __call__(self, session_id: int):
        """
        Завершить экзамен и подсчитать результаты

        :param session_id: ID сессии экзамена
        :raises ValueError: если сессия не найдена или уже завершена
        """
        # Получаем сессию
        session = self._exam_session_repository.get_session_by_id(session_id)
        if session is None:
            raise ValueError(f"Session {session_id} not found")

        if session.status != ExamSessionStatus.ACTIVE:
            raise ValueError(f"Session {session_id} is not active")

        # Получаем все ответы
        answers = self._exam_session_repository.get_all_session_answers(session_id)

        # Подсчитываем баллы
        correct_count = sum(1 for answer in answers if answer.is_correct)
        total_score = float(correct_count)

        # Обновляем сессию
        session.status = ExamSessionStatus.COMPLETED
        session.completed_at = datetime.now(UTC)
        session.total_score = total_score

        self._exam_session_repository.update_session(session)

        # Обновляем назначение экзамена
        assignment = self._exam_assignment_repository.find_by_id(session.exam_assignment_id)
        if assignment:
            assignment.status = ExamAssignmentStatus.COMPLETED
            assignment.completed_at = session.completed_at
            assignment.score = total_score
            assignment.max_score = session.max_possible_score
            self._exam_assignment_repository.update(assignment)

        return session

