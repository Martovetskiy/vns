from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.application.usecase.register_user_use_case import RegisterUserUseCase
from src.config import SUPER_ADMIN_IDS
from src.presentation.handler.keyboard.shared_keyboard import get_shared_main_menu
from src.presentation.handler.error_handler import ErrorHandler
from src.domain.entity.user import UserRole


class RegistrationStates(StatesGroup):
    waiting_for_invite_code = State()


class SharedHandler:
    def __init__(
            self,
            register_user_use_case: RegisterUserUseCase,
            get_user_by_id_use_case: GetUserByIdUseCase,
    ):
        self.router = Router()
        self.register_user_use_case = register_user_use_case
        self.get_user_by_id_use_case = get_user_by_id_use_case

        self._register_handlers()

    def _register_handlers(self):
        self.router.message.register(self.start_command_handler, Command("start"))
        self.router.callback_query.register(self.start_registration_callback, F.data == "start_registration")
        self.router.message.register(self.process_invite_code, RegistrationStates.waiting_for_invite_code)

    async def process_invite_code(self, message: types.Message, state: FSMContext):
        code = message.text.strip().upper()
        try:
            user = self.register_user_use_case(
                telegram_id=message.from_user.id,
                name=message.from_user.first_name,
                code=code
            )
            await message.answer(
                f"✅ <b>Регистрация успешна!</b>\n\n"
                f"Добро пожаловать, {user.name}!\n\n"
                f"ℹ️ <i>Бот находится в раннем доступе и активно разрабатывается.</i>\n"
                f"<i>Если возникнут вопросы, пишите @rednoir_tech</i>",
                reply_markup=get_shared_main_menu(user_role=user.role)
            )
            await state.clear()
        except ValueError as e:
            await message.answer(
                f"❌ <b>Неверный код приглашения</b>\n\n"
                f"{str(e)}\n\n"
                f"Попробуйте еще раз или обратитесь к администратору."
            )
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.CANDIDATE)
            await message.answer(error_message)
    async def start_registration_callback(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Обработчик кнопки 'Зарегистрироваться'"""
        await callback_query.message.edit_text(
            "👋 <b>Добро пожаловать в VanessaBot!</b>\n\n"
            "🤖 Я помогу вам подготовиться к профессиональным экзаменам.\n\n"
            "🎫 Для начала работы введите <b>код приглашения</b>,\n"
            "который вы получили от администратора:"
        )
        await state.set_state(RegistrationStates.waiting_for_invite_code)
        await callback_query.answer()


    async def start_command_handler(self, message: types.Message, state: FSMContext):
        existing_user = self.get_user_by_id_use_case(message.from_user.id)

        if existing_user is not None:
            await message.answer(
                f"✅ <b>С возвращением!</b>\n\n"
                f"Привет, {existing_user.name}!\n\n"
                f"ℹ️ <i>Бот находится в раннем доступе и активно разрабатывается.</i>\n"
                f"<i>Если возникнут вопросы, пишите @rednoir_tech</i>",
                reply_markup=get_shared_main_menu(user_role=existing_user.role)
            )
            return

        if message.from_user.id in SUPER_ADMIN_IDS:
            try:
                existing_user = self.register_user_use_case(message.from_user.id, message.from_user.first_name)
                await message.answer(
                    f"✅ <b>Регистрация успешна!</b>\n\n"
                    f"Добро пожаловать, {existing_user.name}!\n\n"
                    f"ℹ️ <i>Бот находится в раннем доступе и активно разрабатывается.</i>\n"
                    f"<i>Если возникнут вопросы, пишите @rednoir_tech</i>",
                    reply_markup=get_shared_main_menu(user_role=existing_user.role)
                )
                return
            except Exception as e:
                error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
                await message.answer(error_message)
                return
        else:
            await message.answer(
                "👋 <b>Добро пожаловать в VanessaBot!</b>\n\n"
                "🤖 Я помогу вам подготовиться к профессиональным экзаменам.\n\n"
                "🎫 Для начала работы введите <b>код приглашения</b>,\n"
                "который вы получили от администратора:"
            )
            await state.set_state(RegistrationStates.waiting_for_invite_code)
            return

