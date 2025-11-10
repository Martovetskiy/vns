from src.domain.entity.user_settings import UserSettings
from src.domain.repository.user_settings_repository import UserSettingsRepository


class UpdateLearningModeUseCase:
    """Use case для обновления режима заучивания"""

    def __init__(self, user_settings_repository: UserSettingsRepository):
        self._user_settings_repository = user_settings_repository

    def __call__(self, user_id: int, enabled: bool) -> UserSettings:
        """
        Обновить режим заучивания для пользователя.

        Args:
            user_id: Telegram ID пользователя
            enabled: True - включить режим, False - выключить

        Returns:
            Обновленные настройки пользователя
        """
        settings = self._user_settings_repository.get_by_user_id(user_id)

        # Если настроек нет, создаем новые
        if settings is None:
            settings = UserSettings(user_id=user_id, learning_mode_enabled=enabled)
            return self._user_settings_repository.save(settings)

        # Обновляем существующие настройки
        settings.learning_mode_enabled = enabled
        return self._user_settings_repository.update(settings)

