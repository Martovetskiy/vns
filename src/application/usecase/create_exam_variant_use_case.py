from src.domain.entity.exam import ExamVariant, ExamVariantTheme
from src.domain.repository.exam_variant_repository import ExamVariantRepository
from src.domain.repository.theme_repository import ThemeRepository


class CreateExamVariantUseCase:
    def __init__(
        self,
        exam_variant_repository: ExamVariantRepository,
        theme_repository: ThemeRepository
    ):
        self._exam_variant_repository = exam_variant_repository
        self._theme_repository = theme_repository

    def __call__(
        self,
        name: str,
        theme_ids: list[int],
        total_questions: int,
        created_by_user_id: int,
        description: str | None = None
    ) -> ExamVariant:
        """
        Создает вариант экзамена с указанными темами.

        Args:
            name: Название экзамена
            theme_ids: Список ID тем для экзамена
            total_questions: Общее количество вопросов в экзамене
            created_by_user_id: ID пользователя, создавшего экзамен
            description: Описание экзамена (опционально)

        Returns:
            Созданный вариант экзамена

        Raises:
            ValueError: Если параметры невалидны
        """
        # Валидация
        if not theme_ids:
            raise ValueError("Необходимо выбрать хотя бы одну тему")

        if total_questions < len(theme_ids):
            raise ValueError(
                f"Количество вопросов ({total_questions}) не может быть меньше "
                f"количества выбранных тем ({len(theme_ids)})"
            )

        # Проверяем, что все темы существуют и подсчитываем максимальное количество вопросов
        max_questions = 0
        for theme_id in theme_ids:
            theme = self._theme_repository.find_by_id(theme_id)
            if theme is None:
                raise ValueError(f"Тема с ID {theme_id} не найдена")

            questions_count = self._theme_repository.count_questions_by_theme_id(theme_id)
            max_questions += questions_count

        if total_questions > max_questions:
            raise ValueError(
                f"Количество вопросов ({total_questions}) превышает максимально "
                f"возможное ({max_questions}) для выбранных тем"
            )

        # Создаем вариант экзамена
        exam_variant = ExamVariant(
            name=name,
            description=description,
            total_questions=total_questions,
            created_by_user_id=created_by_user_id
        )

        exam_variant = self._exam_variant_repository.add(exam_variant)

        # Связываем темы с экзаменом
        for theme_id in theme_ids:
            exam_variant_theme = ExamVariantTheme(
                exam_variant_id=exam_variant.id,
                theme_id=theme_id
            )
            self._exam_variant_repository.add_theme_to_exam(exam_variant_theme)

        return exam_variant

