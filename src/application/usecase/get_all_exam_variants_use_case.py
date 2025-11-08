from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.entity.exam import ExamVariant


class GetAllExamVariantsUseCase:
    def __init__(self, exam_variant_repository: ExamVariantRepository):
        self._exam_variant_repository = exam_variant_repository

    def __call__(self) -> list[ExamVariant]:
        """
        Возвращает список всех вариантов экзаменов.

        Returns:
            Список всех вариантов экзаменов
        """
        return self._exam_variant_repository.find_all()

