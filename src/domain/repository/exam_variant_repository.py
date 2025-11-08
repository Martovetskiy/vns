from abc import abstractmethod
from typing import List

from src.domain.entity.exam import ExamVariant, ExamVariantTheme
from src.domain.repository.base_repository import BaseRepository


class ExamVariantRepository(BaseRepository[int, ExamVariant]):
    @abstractmethod
    def find_all(self) -> List[ExamVariant]:
        pass

    @abstractmethod
    def find_by_id_with_themes(self, exam_variant_id: int) -> ExamVariant | None:
        """Находит вариант экзамена с загруженными темами"""
        pass

    @abstractmethod
    def add_theme_to_exam(self, exam_variant_theme: ExamVariantTheme) -> ExamVariantTheme:
        """Добавляет тему к варианту экзамена"""
        pass

    @abstractmethod
    def get_themes_for_exam(self, exam_variant_id: int) -> List[int]:
        """Возвращает список ID тем для варианта экзамена"""
        pass


