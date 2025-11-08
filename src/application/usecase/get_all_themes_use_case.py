from src.domain.repository.theme_repository import ThemeRepository
from src.domain.entity.theme import Theme


class GetAllThemesUseCase:
    def __init__(self, theme_repository: ThemeRepository):
        self._theme_repository = theme_repository

    def __call__(self) -> list[Theme]:
        """
        Возвращает список всех тем.

        Returns:
            Список всех тем
        """
        return self._theme_repository.find_all()