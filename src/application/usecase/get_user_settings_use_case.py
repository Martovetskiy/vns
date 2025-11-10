from typing import Optional
from src.domain.entity.user_settings import UserSettings
from src.domain.repository.user_settings_repository import UserSettingsRepository


class GetUserSettingsUseCase:
    """Use case для получения настроек пользователя"""

    def __init__(self, user_settings_repository: UserSettingsRepository):
        self._user_settings_repository = user_settings_repository

    def __call__(self, user_id: int) -> Optional[UserSettings]:
        """
        Получить настройки пользователя. Если настроек нет, создает настройки по умолчанию.

        Args:
            user_id: Telegram ID пользователя

        Returns:
            Настройки пользователя
        """
        settings = self._user_settings_repository.get_by_user_id(user_id)

        # Если настроек нет, создаем с дефолтными значениями
        if settings is None:
            settings = UserSettings(user_id=user_id, learning_mode_enabled=False)
            settings = self._user_settings_repository.save(settings)

        return settings

