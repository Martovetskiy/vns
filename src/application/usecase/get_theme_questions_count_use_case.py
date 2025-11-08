from src.domain.repository.theme_repository import ThemeRepository


class GetThemeQuestionsCountUseCase:
    def __init__(self, theme_repository: ThemeRepository):
        self._theme_repository = theme_repository

    def __call__(self, theme_ids: list[int]) -> dict[int, int]:
        """
        Возвращает количество вопросов для каждой темы.

        Args:
            theme_ids: Список ID тем

        Returns:
            Словарь {theme_id: questions_count}
        """
        result = {}
        for theme_id in theme_ids:
            count = self._theme_repository.count_questions_by_theme_id(theme_id)
            result[theme_id] = count
        return result


