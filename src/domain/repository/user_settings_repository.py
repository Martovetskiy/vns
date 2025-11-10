from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entity.user_settings import UserSettings


class UserSettingsRepository(ABC):
    """Репозиторий для работы с настройками пользователей"""

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> Optional[UserSettings]:
        """Получить настройки пользователя по ID"""
        pass

    @abstractmethod
    def save(self, settings: UserSettings) -> UserSettings:
        """Сохранить настройки пользователя"""
        pass

    @abstractmethod
    def update(self, settings: UserSettings) -> UserSettings:
        """Обновить настройки пользователя"""
        pass

    @abstractmethod
    def delete(self, user_id: int) -> None:
        """Удалить настройки пользователя"""
        pass

