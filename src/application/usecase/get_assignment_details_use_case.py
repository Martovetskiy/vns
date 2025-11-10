"""Use case для получения детальной статистики по назначению экзамена"""
from typing import List, Dict, Any, Optional

from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.domain.repository.exam_session_repository import ExamSessionRepository
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.repository.question_repository import QuestionRepository
from src.domain.entity.exam_assignment import ExamAssignment


class AssignmentDetailDTO:
    """DTO для детальной информации о назначении"""
    def __init__(
        self,
        assignment: ExamAssignment,
        exam_name: str,
        exam_description: Optional[str],
        total_questions: int,
        sessions: List[Dict[str, Any]],
        themes: List[str]
    ):
        self.assignment = assignment
        self.exam_name = exam_name
        self.exam_description = exam_description
        self.total_questions = total_questions
        self.sessions = sessions
        self.themes = themes


class GetAssignmentDetailsUseCase:
    """Use case для получения детальной информации о назначении экзамена"""

    def __init__(
        self,
        exam_assignment_repository: ExamAssignmentRepository,
        exam_session_repository: ExamSessionRepository,
        exam_variant_repository: ExamVariantRepository,
        question_repository: QuestionRepository,
    ):
        self.exam_assignment_repository = exam_assignment_repository
        self.exam_session_repository = exam_session_repository
        self.exam_variant_repository = exam_variant_repository
        self.question_repository = question_repository

    def __call__(self, assignment_id: int) -> Optional[AssignmentDetailDTO]:
        """
        Получить детальную информацию о назначении экзамена

        Args:
            assignment_id: ID назначения экзамена

        Returns:
            AssignmentDetailDTO с детальной информацией или None
        """
        # Получаем назначение
        assignment = self.exam_assignment_repository.find_by_id(assignment_id)
        if not assignment:
            return None

        # Получаем вариант экзамена
        exam_variant = self.exam_variant_repository.find_by_id(assignment.exam_variant_id)
        if not exam_variant:
            return None

        # Получаем информацию о темах
        themes = [theme.name for theme in exam_variant.themes] if hasattr(exam_variant, 'themes') and exam_variant.themes else []

        # Получаем все сессии для этого назначения (включая завершенные)
        sessions_data = []

        # Получаем активную сессию
        active_session = self.exam_session_repository.get_active_session_by_assignment(assignment_id)

        # Если есть активная сессия или экзамен начат - получаем данные
        if active_session or assignment.started_at:
            session = active_session
            if session:
                # Получаем все ответы пользователя
                answers = self.exam_session_repository.get_all_session_answers(session.id)

                # Получаем вопросы сессии
                session_questions = self.exam_session_repository.get_session_questions(session.id)

                # Создаем детальную информацию по ответам
                question_details = []
                for sq in session_questions:
                    question = self.question_repository.find_by_id(sq.question_id)
                    if not question:
                        continue

                    # Находим ответ пользователя на этот вопрос
                    user_answer = next((a for a in answers if a.question_id == sq.question_id), None)

                    if user_answer:
                        # Находим выбранный ответ
                        selected_answer = None
                        if user_answer.selected_answer_id:
                            selected_answer = next(
                                (a for a in question.answers if a.id == user_answer.selected_answer_id),
                                None
                            )

                        # Находим правильный ответ
                        correct_answer = next((a for a in question.answers if a.is_correct), None)

                        question_details.append({
                            'question_order': sq.question_order + 1,
                            'question_text': question.content,
                            'theme': question.theme.name if hasattr(question, 'theme') and question.theme else 'Неизвестная тема',
                            'selected_answer': selected_answer.content if selected_answer else 'Пропущен',
                            'correct_answer': correct_answer.content if correct_answer else 'N/A',
                            'is_correct': user_answer.is_correct,
                            'time_spent': user_answer.time_spent_seconds,
                            'answered_at': user_answer.answered_at
                        })

                # Сортируем по порядку вопросов
                question_details.sort(key=lambda x: x['question_order'])

                # Подсчет статистики
                total_answered = len([q for q in question_details])
                correct_count = len([q for q in question_details if q['is_correct']])
                incorrect_count = len([q for q in question_details if not q['is_correct'] and q['selected_answer'] != 'Пропущен'])
                skipped_count = len([q for q in question_details if q['selected_answer'] == 'Пропущен'])
                total_time = sum(q['time_spent'] for q in question_details)
                avg_time = total_time / total_answered if total_answered > 0 else 0

                sessions_data.append({
                    'session_id': session.id,
                    'status': session.status.value,
                    'started_at': session.started_at,
                    'completed_at': session.completed_at,
                    'total_score': session.total_score,
                    'max_possible_score': session.max_possible_score,
                    'total_questions': len(session_questions),
                    'answered': total_answered,
                    'correct': correct_count,
                    'incorrect': incorrect_count,
                    'skipped': skipped_count,
                    'total_time_seconds': total_time,
                    'average_time_seconds': int(avg_time),
                    'question_details': question_details
                })

        return AssignmentDetailDTO(
            assignment=assignment,
            exam_name=exam_variant.name,
            exam_description=exam_variant.description,
            total_questions=exam_variant.total_questions,
            sessions=sessions_data,
            themes=themes
        )

