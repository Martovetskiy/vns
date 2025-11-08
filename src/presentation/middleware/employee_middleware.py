import logging
from typing import Callable, Dict, Any, Awaitable

from aiogram.dispatcher.middlewares.base import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.presentation.handler.keyboard.shared_keyboard import get_registration_keyboard

logger = logging.getLogger(__name__)


class EmployeeMiddleware(BaseMiddleware):
    """
    Middleware для проверки регистрации работников.
    Проверяет, что пользователь зарегистрирован в БД.
    Если нет - предлагает зарегистрироваться.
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
            logger.warning("EmployeeMiddleware: Не удалось получить telegram_id")
            return await handler(event, data)

        # Проверяем, зарегистрирован ли пользователь в БД
        try:
            user = self.get_user_by_id_use_case(telegram_id)

            if user is None:
                logger.warning(f"EmployeeMiddleware: Пользователь {telegram_id} не найден в БД")
                await self._send_registration_prompt(event)
                return

            logger.info(f"EmployeeMiddleware: Пользователь {telegram_id} прошел проверку")
            return await handler(event, data)

        except Exception as e:
            logger.error(f"EmployeeMiddleware: Ошибка при проверке пользователя {telegram_id}: {e}")
            await self._send_error(event)
            return

    @staticmethod
    async def _send_registration_prompt(event: TelegramObject):
        """Предлагает пользователю зарегистрироваться"""
        message_text = (
            "⚠️ <b>Вы не зарегистрированы в системе</b>\n\n"
            "Для доступа к функциям работника необходимо зарегистрироваться.\n\n"
            "Пожалуйста, используйте команду /start для регистрации."
        )
        try:
            if isinstance(event, Message):
                await event.answer(message_text, reply_markup=get_registration_keyboard())
            elif isinstance(event, CallbackQuery):
                await event.message.edit_text(message_text, reply_markup=get_registration_keyboard())
                await event.answer("Необходима регистрация", show_alert=True)
        except Exception as e:
            logger.error(f"Ошибка при отправке запроса на регистрацию: {e}")

    @staticmethod
    async def _send_error(event: TelegramObject):
        """Отправляет сообщение об ошибке"""
        message_text = "❌ Произошла ошибка при проверке регистрации. Попробуйте позже."
        try:
            if isinstance(event, Message):
                await event.answer(message_text)
            elif isinstance(event, CallbackQuery):
                await event.answer(message_text, show_alert=True)
        except Exception as e:
            logger.error(f"Ошибка при отправке сообщения об ошибке: {e}")

