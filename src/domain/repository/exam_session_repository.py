"""Репозиторий для работы с сессиями экзаменов"""
from abc import ABC, abstractmethod
from typing import Optional, List
from src.domain.entity.exam_session import ExamSession, ExamSessionQuestion, ExamQuestionAnswer


class ExamSessionRepository(ABC):
    """Базовый репозиторий для сессий экзаменов"""

    @abstractmethod
    def create_session(self, session: ExamSession) -> ExamSession:
        """Создать новую сессию экзамена"""
        pass

    @abstractmethod
    def get_session_by_id(self, session_id: int) -> Optional[ExamSession]:
        """Получить сессию по ID"""
        pass

    @abstractmethod
    def get_active_session_by_assignment(self, exam_assignment_id: int) -> Optional[ExamSession]:
        """Получить активную сессию для назначения экзамена"""
        pass

    @abstractmethod
    def update_session(self, session: ExamSession) -> ExamSession:
        """Обновить сессию"""
        pass

    @abstractmethod
    def add_session_question(self, question: ExamSessionQuestion) -> ExamSessionQuestion:
        """Добавить вопрос в сессию"""
        pass

    @abstractmethod
    def get_session_questions(self, session_id: int) -> List[ExamSessionQuestion]:
        """Получить все вопросы сессии"""
        pass

    @abstractmethod
    def add_question_answer(self, answer: ExamQuestionAnswer) -> ExamQuestionAnswer:
        """Записать ответ пользователя на вопрос"""
        pass

    @abstractmethod
    def get_question_answer(self, session_id: int, question_id: int) -> Optional[ExamQuestionAnswer]:
        """Получить ответ пользователя на конкретный вопрос"""
        pass

    @abstractmethod
    def get_all_session_answers(self, session_id: int) -> List[ExamQuestionAnswer]:
        """Получить все ответы в рамках сессии"""
        pass

    @abstractmethod
    def get_answered_question_count(self, session_id: int) -> int:
        """Получить количество отвеченных вопросов в сессии"""
        pass

