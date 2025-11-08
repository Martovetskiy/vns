from abc import abstractmethod
from typing import List

from src.domain.entity.theme import Theme
from src.domain.repository.base_repository import BaseRepository


class ThemeRepository(BaseRepository[int, Theme]):
    @abstractmethod
    def find_all(self) -> List[Theme]:
        pass

    @abstractmethod
    def count_questions_by_theme_id(self, theme_id: int) -> int:
        """Подсчитывает количество вопросов в теме"""
        pass