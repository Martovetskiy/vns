import logging
from typing import Callable, Dict, Any, Awaitable

from aiogram.dispatcher.middlewares.base import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.config import SUPER_ADMIN_IDS
from src.domain.entity.user import UserRole

logger = logging.getLogger(__name__)


class AdminMiddleware(BaseMiddleware):
    """
    Middleware для проверки прав администратора.
    Проверяет, что пользователь является администратором (роль в БД) или суперюзером.
    """

    def __init__(self, get_user_by_id_use_case: GetUserByIdUseCase):
        self.get_user_by_id_use_case = get_user_by_id_use_case
        super().__init__()

    async def __call__(
            self,
            handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
            event: TelegramObject,
            data: Dict[str, Any]
    ) -> Any:
        # Получаем telegram_id из события
        telegram_id = None
        if isinstance(event, Message):
            telegram_id = event.from_user.id
        elif isinstance(event, CallbackQuery):
            telegram_id = event.from_user.id

        if telegram_id is None:
            logger.warning("AdminMiddleware: Не удалось получить telegram_id")
            return await handler(event, data)

        # Проверяем, является ли пользователь суперадмином
        if telegram_id in SUPER_ADMIN_IDS:
            logger.info(f"AdminMiddleware: Пользователь {telegram_id} является суперадмином")
            return await handler(event, data)

        # Проверяем роль пользователя в БД
        try:
            user = self.get_user_by_id_use_case(telegram_id)

            if user is None:
                logger.warning(f"AdminMiddleware: Пользователь {telegram_id} не найден в БД")
                await self._send_access_denied(event, "Доступ запрещен. Вы не зарегистрированы в системе.")
                return

            if user.role != UserRole.ADMIN:
                logger.warning(
                    f"AdminMiddleware: Пользователь {telegram_id} не является администратором (роль: {user.role})")
                await self._send_access_denied(event, "Доступ запрещен. Эта функция доступна только администраторам.")
                return

            logger.info(f"AdminMiddleware: Пользователь {telegram_id} прошел проверку администратора")
            return await handler(event, data)

        except Exception as e:
            logger.error(f"AdminMiddleware: Ошибка при проверке пользователя {telegram_id}: {e}")
            await self._send_access_denied(event, "Произошла ошибка при проверке прав доступа.")
            return

    @staticmethod
    async def _send_access_denied(event: TelegramObject, message: str):
        """Отправляет сообщение об отказе в доступе"""
        try:
            if isinstance(event, Message):
                await event.answer(f"🚫 <b>{message}</b>")
            elif isinstance(event, CallbackQuery):
                await event.answer(message, show_alert=True)
        except Exception as e:
            logger.error(f"Ошибка при отправке сообщения об отказе в доступе: {e}")

