from src.config import SUPER_ADMIN_IDS
from src.domain.entity.user import User, UserRole
from src.domain.repository.user_repository import UserRepository


class UpdateUserRoleUseCase:
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def __call__(self, telegram_id: int, new_role: UserRole) -> User:
        """
        Обновляет роль пользователя

        Args:
            telegram_id: Telegram ID пользователя
            new_role: Новая роль пользователя

        Returns:
            User: Обновленный пользователь

        Raises:
            ValueError: Если пользователь не найден или это супер-админ
        """
        # Проверяем, не является ли пользователь супер-админом
        if telegram_id in SUPER_ADMIN_IDS:
            raise ValueError("Невозможно изменить роль супер-администратора")

        # Проверяем существование пользователя
        user = self._user_repository.find_by_id(telegram_id)
        if user is None:
            raise ValueError(f"Пользователь с ID {telegram_id} не найден")

        # Обновляем роль
        return self._user_repository.update_role(telegram_id, new_role)

