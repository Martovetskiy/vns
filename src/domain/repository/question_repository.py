"""Репозиторий для работы с вопросами"""
from abc import ABC, abstractmethod
from typing import Optional, List
from src.domain.entity.question import Question


class QuestionRepository(ABC):
    """Базовый репозиторий для вопросов"""

    @abstractmethod
    def find_by_id(self, question_id: int) -> Optional[Question]:
        """Получить вопрос по ID"""
        pass

    @abstractmethod
    def find_by_theme_id(self, theme_id: int) -> List[Question]:
        """Получить все вопросы по теме"""
        pass

    @abstractmethod
    def find_random_by_theme_id(self, theme_id: int, count: int) -> List[Question]:
        """Получить случайные вопросы по теме"""
        pass

