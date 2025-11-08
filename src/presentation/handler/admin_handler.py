import logging

from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from src.application.usecase.generate_invite_code_use_case import GenerateInviteCodeUseCase
from src.application.usecase.get_all_users_use_case import GetAllUsersUseCase
from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.domain.entity.user import UserRole
from src.presentation.handler.error_handler import ErrorHandler
from src.presentation.handler.keyboard.admin_keyboard import (
    get_code_created_keyboard,
    get_admin_main_menu
)

logger = logging.getLogger(__name__)



class CreateExamStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_theme_selection = State()
    waiting_for_question_count = State()
    waiting_for_custom_count = State()
    confirming = State()


class AssignExamStates(StatesGroup):
    selecting_exam = State()
    selecting_user = State()
    confirming = State()


class AdminHandler:
    def __init__(
            self,
            generate_invite_code_use_case: GenerateInviteCodeUseCase,
            get_user_by_id_use_case: GetUserByIdUseCase,
            get_all_users_use_case: GetAllUsersUseCase,
    ):
        self.generate_invite_code_use_case = generate_invite_code_use_case
        self.get_user_by_id_use_case = get_user_by_id_use_case
        self.get_all_users_use_case = get_all_users_use_case
        self.router = Router()

        logger.info("Registering AdminHandler handlers...")
        self._register_handlers()

    def _register_handlers(self):
        self.router.callback_query.register(self.main_menu, F.data == f"{UserRole.ADMIN.value}_main_menu")
        self.router.callback_query.register(self.generate_invite_code_for_employee, F.data == f"{UserRole.ADMIN.value}_create_{UserRole.EMPLOYEE.value}_code")
        self.router.callback_query.register(self.generate_invite_code_for_candidate, F.data == f"{UserRole.ADMIN.value}_create_{UserRole.CANDIDATE.value}_code")

    @staticmethod
    async def main_menu(callback_query: types.CallbackQuery, state: FSMContext):
        await state.clear()
        await callback_query.message.edit_text(
            "Главное меню администратора",
            reply_markup=get_admin_main_menu()
        )
        await callback_query.answer()

    async def generate_invite_code_for_employee(self, callback_query: types.CallbackQuery):
        try:
            code = self.generate_invite_code_use_case(user_role=UserRole.EMPLOYEE, created_user_id=callback_query.from_user.id)
            await callback_query.message.edit_text(
                "✅ <b>КОД ДЛЯ РАБОТНИКА СОЗДАН</b>\n\n"
                "🎫 <b>Скопируйте код ниже:</b>\n\n"
                f"<code>{code.code}</code>\n\n"
                "👔 <b>Тип доступа:</b> Работник (полный доступ)\n"
                "🔄 <b>Использований:</b> 1 раз\n\n"
                "📋 <b>Как использовать:</b>\n"
                "1. Нажмите на код выше для копирования\n"
                "2. Отправьте код новому пользователю\n"
                "3. Пользователь отправляет /start боту\n"
                "4. Вводит полученный код\n\n"
                "⚠️ Код одноразовый и будет удален после использования",
                reply_markup=get_code_created_keyboard()
            )
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )

    async def generate_invite_code_for_candidate(self, callback_query: types.CallbackQuery):
        try:
            code = self.generate_invite_code_use_case(user_role=UserRole.CANDIDATE, created_user_id=callback_query.from_user.id)
            await callback_query.message.edit_text(
                "✅ <b>КОД ДЛЯ КАНДИДАТА СОЗДАН</b>\n\n"
                "🎫 <b>Скопируйте код ниже:</b>\n\n"
                f"<code>{code.code}</code>\n\n"
                "👤 <b>Тип доступа:</b> Кандидат (прохождение экзаменов)\n"
                "🔄 <b>Использований:</b> 1 раз\n\n"
                "📋 <b>Как использовать:</b>\n"
                "1. Нажмите на код выше для копирования\n"
                "2. Отправьте код кандидату\n"
                "3. Кандидат отправляет /start боту\n"
                "4. Вводит полученный код\n\n"
                "⚠️ Код одноразовый и будет удален после использования",
                reply_markup=get_code_created_keyboard()
            )
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )

