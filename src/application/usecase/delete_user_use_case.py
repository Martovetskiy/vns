from src.config import SUPER_ADMIN_IDS
from src.domain.repository.user_repository import UserRepository


class DeleteUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def __call__(self, telegram_id: int) -> None:
        """
        Удаляет пользователя

        Args:
            telegram_id: Telegram ID пользователя

        Raises:
            ValueError: Если пользователь не найден или это супер-админ
        """
        # Проверяем, не является ли пользователь супер-админом
        if telegram_id in SUPER_ADMIN_IDS:
            raise ValueError("Невозможно удалить супер-администратора")

        # Проверяем существование пользователя
        user = self._user_repository.find_by_id(telegram_id)
        if user is None:
            raise ValueError(f"Пользователь с ID {telegram_id} не найден")

        # Удаляем пользователя
        self._user_repository.delete_by_id(telegram_id)

