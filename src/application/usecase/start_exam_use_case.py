"""Use case для начала экзамена"""
from datetime import datetime, UTC
import random
import logging
from typing import List

from src.domain.entity.exam_session import ExamSession, ExamSessionStatus, ExamSessionQuestion
from src.domain.entity.exam_assignment import ExamAssignmentStatus
from src.domain.entity.question import Question
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.repository.question_repository import QuestionRepository

logger = logging.getLogger(__name__)


class StartExamUseCase:
    """Начать экзамен - создать сессию и сгенерировать вопросы"""

    def __init__(
            self,
            exam_session_repository: ExamSessionRepository,
            exam_assignment_repository: ExamAssignmentRepository,
            exam_variant_repository: ExamVariantRepository,
            question_repository: QuestionRepository
    ):
        self._exam_session_repository = exam_session_repository
        self._exam_assignment_repository = exam_assignment_repository
        self._exam_variant_repository = exam_variant_repository
        self._question_repository = question_repository

    def __call__(self, exam_assignment_id: int, user_id: int) -> ExamSession:
        """
        Начать экзамен

        :param exam_assignment_id: ID назначения экзамена
        :param user_id: ID пользователя
        :return: Созданная сессия экзамена
        :raises ValueError: если экзамен уже начат или назначение не найдено
        """
        # Проверяем существование назначения
        assignment = self._exam_assignment_repository.find_by_id(exam_assignment_id)
        if assignment is None:
            raise ValueError(f"Exam assignment with id {exam_assignment_id} not found")

        # Проверяем, что экзамен назначен именно этому пользователю
        if assignment.assigned_to_user_id != user_id:
            raise ValueError("This exam is not assigned to you")

        # Проверяем статус
        if assignment.status != ExamAssignmentStatus.PENDING:
            raise ValueError(f"Cannot start exam with status {assignment.status}")

        # Проверяем, что нет активной сессии
        existing_session = self._exam_session_repository.get_active_session_by_assignment(exam_assignment_id)
        if existing_session is not None:
            raise ValueError("Exam session already exists")

        # Получаем вариант экзамена с темами
        exam_variant = self._exam_variant_repository.find_by_id_with_themes(assignment.exam_variant_id)
        if exam_variant is None:
            raise ValueError(f"Exam variant with id {assignment.exam_variant_id} not found")

        logger.info(f"Starting exam for variant {exam_variant.id}, name: {exam_variant.name}")
        logger.info(f"Exam has {len(exam_variant.themes) if exam_variant.themes else 0} themes")

        # Создаем сессию
        session = ExamSession(
            exam_assignment_id=exam_assignment_id,
            user_id=user_id,
            status=ExamSessionStatus.ACTIVE,
            started_at=datetime.now(UTC),
            max_possible_score=float(exam_variant.total_questions)
        )
        session = self._exam_session_repository.create_session(session)
        logger.info(f"Created exam session {session.id}")

        # Генерируем вопросы
        all_questions = self._generate_exam_questions(exam_variant)
        logger.info(f"Generated {len(all_questions)} total questions")

        # Перемешиваем вопросы
        random.shuffle(all_questions)

        # Ограничиваем количество вопросов до total_questions
        selected_questions = all_questions[:exam_variant.total_questions]
        logger.info(f"Selected {len(selected_questions)} questions for exam")

        # Сохраняем вопросы в сессию
        now = datetime.now(UTC)
        for order, question in enumerate(selected_questions):
            session_question = ExamSessionQuestion(
                exam_session_id=session.id,
                question_id=question.id,
                question_order=order,
                shown_at=now
            )
            self._exam_session_repository.add_session_question(session_question)
            logger.debug(f"Added question {question.id} at position {order}")

        # Обновляем статус назначения
        assignment.status = ExamAssignmentStatus.IN_PROGRESS
        assignment.started_at = session.started_at
        self._exam_assignment_repository.update(assignment)

        return session

    def _generate_exam_questions(self, exam_variant) -> List[Question]:
        """Генерирует список вопросов для экзамена из всех тем"""
        all_questions = []

        if not exam_variant.themes:
            logger.error(f"Exam variant {exam_variant.id} has no themes")
            raise ValueError(f"Exam variant {exam_variant.id} has no themes")

        logger.info(f"Generating questions for {len(exam_variant.themes)} themes")
        for theme in exam_variant.themes:
            logger.info(f"Loading questions for theme {theme.id}: {theme.name}")
            # Получаем все вопросы по теме
            theme_questions = self._question_repository.find_by_theme_id(theme.id)
            logger.info(f"Found {len(theme_questions)} questions for theme {theme.id}")
            if theme_questions:
                all_questions.extend(theme_questions)

        if not all_questions:
            logger.error(f"No questions found for exam variant {exam_variant.id}")
            raise ValueError(f"No questions found for exam variant {exam_variant.id}")

        return all_questions

