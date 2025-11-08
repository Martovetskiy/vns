from aiogram import Router, types, F
import logging

from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.domain.entity.user import UserRole
from src.presentation.handler.keyboard.employee_keyboard import (
    get_employee_main_menu,
    get_back_to_employee_menu,
)
from src.presentation.handler.error_handler import ErrorHandler

logger = logging.getLogger(__name__)


class EmployeeHandler:
    def __init__(
            self,
            get_user_by_id_use_case: GetUserByIdUseCase,
    ):
        self.get_user_by_id_use_case = get_user_by_id_use_case
        self.router = Router()

        logger.info("Registering EmployeeHandler handlers...")
        self._register_handlers()

    def _register_handlers(self):
        self.router.callback_query.register(self.main_menu, F.data == f"{UserRole.EMPLOYEE.value}_main_menu")
        self.router.callback_query.register(self.profile_callback, F.data == f"{UserRole.EMPLOYEE.value}_profile")
        logger.info("EmployeeHandler handlers registered")

    @staticmethod
    async def main_menu(callback_query: types.CallbackQuery):
        new_text = "Главное меню работника"
        new_markup = get_employee_main_menu()

        # Проверяем, нужно ли обновлять сообщение
        if callback_query.message.text == new_text and callback_query.message.reply_markup == new_markup:
            await callback_query.answer()
            return

        await callback_query.message.edit_text(
            new_text,
            reply_markup=new_markup
        )
        await callback_query.answer()

    async def profile_callback(self, callback_query: types.CallbackQuery):
        try:
            user = self.get_user_by_id_use_case(callback_query.from_user.id)
            if user is None:
                await callback_query.answer("Пользователь не найден", show_alert=True)
                return
            text = (
                f"👤 <b>Профиль работника</b>\n\n"
                f"<b>Имя:</b> {user.name}\n"
                f"<b>Роль:</b> Работник\n"
                f"<b>Telegram ID:</b> <code>{user.telegram_id}</code>\n"
                f"<b>Дата регистрации:</b> {user.created_at.strftime('%d.%m.%Y %H:%M')}\n"
                f"<b>Активен до:</b> {user.active_until.strftime('%d.%m.%Y %H:%M')}\n"
            )
            await callback_query.message.edit_text(text, reply_markup=get_back_to_employee_menu())
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)