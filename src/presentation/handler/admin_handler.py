import logging

from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from src.application.usecase.assign_exam_use_case import AssignExamUseCase
from src.application.usecase.create_exam_variant_use_case import CreateExamVariantUseCase
from src.application.usecase.delete_user_use_case import DeleteUserUseCase
from src.application.usecase.generate_invite_code_use_case import GenerateInviteCodeUseCase
from src.application.usecase.get_all_exam_variants_use_case import GetAllExamVariantsUseCase
from src.application.usecase.get_all_themes_use_case import GetAllThemesUseCase
from src.application.usecase.get_all_users_use_case import GetAllUsersUseCase
from src.application.usecase.get_theme_questions_count_use_case import GetThemeQuestionsCountUseCase
from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.application.usecase.update_user_role_use_case import UpdateUserRoleUseCase
from src.application.usecase.get_user_statistics_use_case import GetUserStatisticsUseCase
from src.application.usecase.get_assignment_details_use_case import GetAssignmentDetailsUseCase
from src.config import SUPER_ADMIN_IDS
from src.domain.entity.user import UserRole
from src.presentation.handler.error_handler import ErrorHandler
from src.presentation.handler.keyboard.admin_keyboard import (
    get_code_created_keyboard,
    get_admin_main_menu,
    get_themes_selection_keyboard,
    get_question_count_keyboard,
    get_exam_confirm_keyboard,
    get_back_to_admin_menu,
    get_exam_description_keyboard,
    get_custom_count_keyboard,
    get_users_list_keyboard,
    get_user_management_keyboard,
    get_confirm_user_action_keyboard,
    get_exam_variants_list_keyboard,
    get_candidates_list_keyboard,
    get_exam_assignment_confirm_keyboard,
    get_exam_deadline_keyboard,
    get_back_to_deadline_keyboard,
    get_user_statistics_keyboard,
    get_assignment_details_keyboard
)
from src.presentation.handler.keyboard.candidate_keyboard import get_notification_keyboard
from src.presentation.handler.keyboard.employee_keyboard import get_employee_notification_keyboard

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
    selecting_deadline = State()
    waiting_for_custom_deadline = State()
    confirming = State()


class AdminHandler:
    def __init__(
            self,
            update_user_role_use_case: UpdateUserRoleUseCase,
            delete_user_use_case: DeleteUserUseCase,
            generate_invite_code_use_case: GenerateInviteCodeUseCase,
            get_user_by_id_use_case: GetUserByIdUseCase,
            get_all_users_use_case: GetAllUsersUseCase,
            create_exam_variant_use_case: CreateExamVariantUseCase,
            get_all_themes_use_case: GetAllThemesUseCase,
            get_theme_questions_count_use_case: GetThemeQuestionsCountUseCase,
            get_all_exam_variants_use_case: GetAllExamVariantsUseCase,
            assign_exam_use_case: AssignExamUseCase,
            get_assignment_details_use_case: GetAssignmentDetailsUseCase,
            get_user_statistics_use_case: GetUserStatisticsUseCase,
    ):
        self.update_user_role_use_case = update_user_role_use_case
        self.delete_user_use_case = delete_user_use_case
        self.generate_invite_code_use_case = generate_invite_code_use_case
        self.get_user_by_id_use_case = get_user_by_id_use_case
        self.get_all_users_use_case = get_all_users_use_case
        self.create_exam_variant_use_case = create_exam_variant_use_case
        self.get_all_themes_use_case = get_all_themes_use_case
        self.get_theme_questions_count_use_case = get_theme_questions_count_use_case
        self.get_all_exam_variants_use_case = get_all_exam_variants_use_case
        self.assign_exam_use_case = assign_exam_use_case
        self.get_assignment_details_use_case = get_assignment_details_use_case
        self.get_user_statistics_use_case = get_user_statistics_use_case
        self.router = Router()

        logger.info("Registering AdminHandler handlers...")
        self._register_handlers()

    def _register_handlers(self):
        self.router.callback_query.register(self.main_menu, F.data == f"{UserRole.ADMIN.value}_main_menu")
        self.router.callback_query.register(self.generate_invite_code_for_employee, F.data == f"{UserRole.ADMIN.value}_create_{UserRole.EMPLOYEE.value}_code")
        self.router.callback_query.register(self.generate_invite_code_for_candidate, F.data == f"{UserRole.ADMIN.value}_create_{UserRole.CANDIDATE.value}_code")

        # Обработчики управления пользователями
        self.router.callback_query.register(self.show_users_list, F.data == f"{UserRole.ADMIN.value}_manage_users")
        self.router.callback_query.register(self.show_users_page, F.data.startswith(f"{UserRole.ADMIN.value}_users_page_"))
        self.router.callback_query.register(self.show_user_details, F.data.startswith(f"{UserRole.ADMIN.value}_select_user_"))
        self.router.callback_query.register(self.request_change_role, F.data.startswith(f"{UserRole.ADMIN.value}_change_role_"))
        self.router.callback_query.register(self.request_delete_user, F.data.startswith(f"{UserRole.ADMIN.value}_delete_user_"))
        self.router.callback_query.register(self.confirm_user_action, F.data.startswith(f"{UserRole.ADMIN.value}_confirm_change_role_") | F.data.startswith(f"{UserRole.ADMIN.value}_confirm_delete_user_"))

        # Обработчики статистики пользователей
        self.router.callback_query.register(self.show_user_statistics, F.data.startswith(f"{UserRole.ADMIN.value}_view_stats_"))
        self.router.callback_query.register(self.show_statistics_page, F.data.startswith(f"{UserRole.ADMIN.value}_stats_page_"))
        self.router.callback_query.register(self.show_assignment_details, F.data.startswith(f"{UserRole.ADMIN.value}_assignment_details_"))
        self.router.callback_query.register(self.show_assignment_page, F.data.startswith(f"{UserRole.ADMIN.value}_assignment_page_"))

        # Обработчики назначения экзаменов
        self.router.callback_query.register(self.start_assign_exam, F.data == f"{UserRole.ADMIN.value}_assign_exam")
        self.router.callback_query.register(self.show_exams_page, F.data.startswith(f"{UserRole.ADMIN.value}_exams_page_"))
        self.router.callback_query.register(self.select_exam_for_assignment, F.data.startswith(f"{UserRole.ADMIN.value}_select_exam_"))
        self.router.callback_query.register(self.show_candidates_page, F.data.startswith(f"{UserRole.ADMIN.value}_candidates_page_"))
        self.router.callback_query.register(self.select_candidate_for_assignment, F.data.startswith(f"{UserRole.ADMIN.value}_assign_to_"))
        self.router.callback_query.register(self.select_deadline, F.data.startswith(f"{UserRole.ADMIN.value}_deadline_"))
        self.router.message.register(self.process_custom_deadline, AssignExamStates.waiting_for_custom_deadline)
        self.router.callback_query.register(self.confirm_exam_assignment, F.data.startswith(f"{UserRole.ADMIN.value}_confirm_assign_"))

        # Обработчики для создания экзамена
        self.router.callback_query.register(self.start_create_exam, F.data == f"{UserRole.ADMIN.value}_create_exam")
        self.router.message.register(self.process_exam_name, CreateExamStates.waiting_for_name)
        self.router.message.register(self.process_exam_description, CreateExamStates.waiting_for_description)
        self.router.callback_query.register(self.show_themes_page, F.data.startswith(f"{UserRole.ADMIN.value}_themes_page_"))
        self.router.callback_query.register(self.toggle_theme_selection, F.data.startswith(f"{UserRole.ADMIN.value}_toggle_theme_"))
        self.router.callback_query.register(self.themes_selected, F.data == f"{UserRole.ADMIN.value}_exam_themes_selected")
        self.router.callback_query.register(self.select_question_count, F.data.startswith(f"{UserRole.ADMIN.value}_exam_questions_"))
        self.router.callback_query.register(self.request_custom_count, F.data == f"{UserRole.ADMIN.value}_exam_custom_count")
        self.router.message.register(self.process_custom_count, CreateExamStates.waiting_for_custom_count)
        self.router.callback_query.register(self.confirm_exam_creation, F.data == f"{UserRole.ADMIN.value}_exam_confirm_create")

        # Обработчики кнопок "Назад"
        self.router.callback_query.register(self.back_to_name, F.data == f"{UserRole.ADMIN.value}_exam_back_to_name")
        self.router.callback_query.register(self.back_to_description, F.data == f"{UserRole.ADMIN.value}_exam_back_to_description")
        self.router.callback_query.register(self.back_to_themes, F.data == f"{UserRole.ADMIN.value}_exam_back_to_themes")
        self.router.callback_query.register(self.back_to_count, F.data == f"{UserRole.ADMIN.value}_exam_back_to_count")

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
                f"<code>{code.code}</code>\n\n"
                "🔄 <b>Использований:</b> 1 раз\n\n"
                "📋 <b>Как использовать:</b>\n"
                "1. Нажмите на код выше для копирования\n"
                "2. Отправьте код кандидату\n"
                "3. Кандидат отправляет /start боту\n"
                "4. Вводит полученный код\n\n",
                reply_markup=get_code_created_keyboard()
            )
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )

    # Обработчики создания экзамена
    async def start_create_exam(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Начинает процесс создания экзамена"""
        await state.set_state(CreateExamStates.waiting_for_name)

        message = await callback_query.message.edit_text(
            "📝 <b>СОЗДАНИЕ ЭКЗАМЕНА</b>\n\n"
            "Шаг 1 из 4: Введите название экзамена\n\n"
            "Например: <i>Экзамен по Python для начинающих</i>",
            reply_markup=get_back_to_admin_menu()
        )
        await state.update_data(last_bot_message_id=message.message_id)
        await callback_query.answer()

    async def process_exam_name(self, message: types.Message, state: FSMContext):
        """Обрабатывает название экзамена"""
        exam_name = message.text.strip()

        if len(exam_name) < 3:
            # Удаляем сообщение пользователя
            await message.delete()

            data = await state.get_data()
            last_bot_message_id = data.get("last_bot_message_id")

            # Обновляем предыдущее сообщение бота
            if last_bot_message_id:
                try:
                    new_message = await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text="❌ Название должно содержать минимум 3 символа. Попробуйте еще раз:\n\n"
                             "📝 <b>СОЗДАНИЕ ЭКЗАМЕНА</b>\n\n"
                             "Шаг 1 из 4: Введите название экзамена\n\n"
                             "Например: <i>Экзамен по Python для начинающих</i>",
                        reply_markup=get_back_to_admin_menu()
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
                except Exception:
                    # Если не удалось обновить, отправляем новое
                    new_message = await message.answer(
                        "❌ Название должно содержать минимум 3 символа. Попробуйте еще раз:\n\n"
                        "📝 <b>СОЗДАНИЕ ЭКЗАМЕНА</b>\n\n"
                        "Шаг 1 из 4: Введите название экзамена\n\n"
                        "Например: <i>Экзамен по Python для начинающих</i>",
                        reply_markup=get_back_to_admin_menu()
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
            return

        await state.update_data(exam_name=exam_name)
        await state.set_state(CreateExamStates.waiting_for_description)

        # Удаляем сообщение пользователя
        await message.delete()

        data = await state.get_data()
        last_bot_message_id = data.get("last_bot_message_id")

        # Обновляем предыдущее сообщение бота или отправляем новое
        if last_bot_message_id:
            try:
                new_message = await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=last_bot_message_id,
                    text="✅ Название сохранено!\n\n"
                         "📝 <b>Шаг 2 из 4:</b> Введите описание экзамена\n\n"
                         "Или отправьте <code>-</code> чтобы пропустить этот шаг",
                    reply_markup=get_exam_description_keyboard()
                )
                await state.update_data(last_bot_message_id=new_message.message_id)
            except Exception:
                new_message = await message.answer(
                    "✅ Название сохранено!\n\n"
                    "📝 <b>Шаг 2 из 4:</b> Введите описание экзамена\n\n"
                    "Или отправьте <code>-</code> чтобы пропустить этот шаг",
                    reply_markup=get_exam_description_keyboard()
                )
                await state.update_data(last_bot_message_id=new_message.message_id)
        else:
            new_message = await message.answer(
                "✅ Название сохранено!\n\n"
                "📝 <b>Шаг 2 из 4:</b> Введите описание экзамена\n\n"
                "Или отправьте <code>-</code> чтобы пропустить этот шаг",
                reply_markup=get_exam_description_keyboard()
            )
            await state.update_data(last_bot_message_id=new_message.message_id)

    async def process_exam_description(self, message: types.Message, state: FSMContext):
        """Обрабатывает описание экзамена"""
        description = message.text.strip() if message.text.strip() != "-" else None

        await state.update_data(exam_description=description)
        await state.set_state(CreateExamStates.waiting_for_theme_selection)

        # Удаляем сообщение пользователя
        await message.delete()

        # Получаем все темы
        try:
            themes = self.get_all_themes_use_case()

            if not themes:
                data = await state.get_data()
                last_bot_message_id = data.get("last_bot_message_id")

                if last_bot_message_id:
                    try:
                        await message.bot.edit_message_text(
                            chat_id=message.chat.id,
                            message_id=last_bot_message_id,
                            text="❌ В системе пока нет ни одной темы.\n"
                                 "Сначала необходимо создать темы для экзамена.",
                            reply_markup=get_admin_main_menu()
                        )
                    except Exception:
                        await message.answer(
                            "❌ В системе пока нет ни одной темы.\n"
                            "Сначала необходимо создать темы для экзамена.",
                            reply_markup=get_admin_main_menu()
                        )
                else:
                    await message.answer(
                        "❌ В системе пока нет ни одной темы.\n"
                        "Сначала необходимо создать темы для экзамена.",
                        reply_markup=get_admin_main_menu()
                    )
                await state.clear()
                return

            await state.update_data(available_themes=themes, selected_theme_ids=set(), themes_page=0)

            data = await state.get_data()
            last_bot_message_id = data.get("last_bot_message_id")

            # Обновляем предыдущее сообщение бота или отправляем новое
            if last_bot_message_id:
                try:
                    new_message = await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text="✅ Описание сохранено!\n\n"
                             "📚 <b>Шаг 3 из 4:</b> Выберите темы для экзамена\n\n"
                             "Нажмите на темы, которые хотите включить в экзамен:",
                        reply_markup=get_themes_selection_keyboard(themes, set(), page=0)
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
                except Exception:
                    new_message = await message.answer(
                        "✅ Описание сохранено!\n\n"
                        "📚 <b>Шаг 3 из 4:</b> Выберите темы для экзамена\n\n"
                        "Нажмите на темы, которые хотите включить в экзамен:",
                        reply_markup=get_themes_selection_keyboard(themes, set(), page=0)
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
            else:
                new_message = await message.answer(
                    "✅ Описание сохранено!\n\n"
                    "📚 <b>Шаг 3 из 4:</b> Выберите темы для экзамена\n\n"
                    "Нажмите на темы, которые хотите включить в экзамен:",
                    reply_markup=get_themes_selection_keyboard(themes, set(), page=0)
                )
                await state.update_data(last_bot_message_id=new_message.message_id)
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            data = await state.get_data()
            last_bot_message_id = data.get("last_bot_message_id")

            if last_bot_message_id:
                try:
                    await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text=error_message,
                        reply_markup=get_admin_main_menu()
                    )
                except Exception:
                    await message.answer(
                        error_message,
                        reply_markup=get_admin_main_menu()
                    )
            else:
                await message.answer(
                    error_message,
                    reply_markup=get_admin_main_menu()
                )
            await state.clear()

    async def toggle_theme_selection(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Переключает выбор темы"""
        theme_id = int(callback_query.data.split("_")[-1])

        data = await state.get_data()
        selected_theme_ids = data.get("selected_theme_ids", set())
        available_themes = data.get("available_themes", [])
        current_page = data.get("themes_page", 0)

        # Переключаем выбор
        if theme_id in selected_theme_ids:
            selected_theme_ids.remove(theme_id)
        else:
            selected_theme_ids.add(theme_id)

        await state.update_data(selected_theme_ids=selected_theme_ids)

        # Обновляем клавиатуру с текущей страницей
        try:
            await callback_query.message.edit_text(
                "✅ Описание сохранено!\n\n"
                "📚 <b>Шаг 3 из 4:</b> Выберите темы для экзамена\n\n"
                "Нажмите на темы, которые хотите включить в экзамен:",
                reply_markup=get_themes_selection_keyboard(available_themes, selected_theme_ids, page=current_page)
            )
        except Exception:
            # Если не удалось обновить, просто отвечаем на callback
            pass

        await callback_query.answer()

    async def show_themes_page(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Обрабатывает навигацию по страницам тем"""
        page = int(callback_query.data.split("_")[-1])

        data = await state.get_data()
        selected_theme_ids = data.get("selected_theme_ids", set())
        available_themes = data.get("available_themes", [])

        # Сохраняем текущую страницу
        await state.update_data(themes_page=page)

        # Обновляем клавиатуру
        try:
            await callback_query.message.edit_text(
                "✅ Описание сохранено!\n\n"
                "📚 <b>Шаг 3 из 4:</b> Выберите темы для экзамена\n\n"
                "Нажмите на темы, которые хотите включить в экзамен:",
                reply_markup=get_themes_selection_keyboard(available_themes, selected_theme_ids, page=page)
            )
        except Exception:
            # Если не удалось обновить, просто отвечаем на callback
            pass

        await callback_query.answer()

    async def themes_selected(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Обрабатывает подтверждение выбора тем"""
        data = await state.get_data()
        selected_theme_ids = data.get("selected_theme_ids", set())

        if not selected_theme_ids:
            await callback_query.answer("❌ Выберите хотя бы одну тему!", show_alert=True)
            return

        try:
            # Получаем количество вопросов для каждой темы
            questions_count = self.get_theme_questions_count_use_case(list(selected_theme_ids))

            # Проверяем, что в каждой теме есть вопросы
            themes_without_questions = [
                theme_id for theme_id, count in questions_count.items() if count == 0
            ]

            if themes_without_questions:
                available_themes = data.get("available_themes", [])
                theme_names = [
                    theme.name for theme in available_themes
                    if theme.id in themes_without_questions
                ]
                await callback_query.answer(
                    f"❌ В выбранных темах нет вопросов: {', '.join(theme_names)}",
                    show_alert=True
                )
                return

            min_questions = len(selected_theme_ids)  # Минимум 1 вопрос из каждой темы
            max_questions = sum(questions_count.values())

            await state.update_data(
                questions_count=questions_count,
                min_questions=min_questions,
                max_questions=max_questions
            )
            await state.set_state(CreateExamStates.waiting_for_question_count)

            # Формируем информацию о выбранных темах
            available_themes = data.get("available_themes", [])
            selected_themes = [theme for theme in available_themes if theme.id in selected_theme_ids]

            themes_info = "\n".join([
                f"• {theme.name} ({questions_count[theme.id]} вопросов)"
                for theme in selected_themes
            ])

            message = await callback_query.message.edit_text(
                f"✅ Темы выбраны!\n\n"
                f"📚 <b>Выбранные темы:</b>\n{themes_info}\n\n"
                f"📊 <b>Шаг 4 из 4:</b> Выберите количество вопросов в экзамене\n\n"
                f"Минимум: {min_questions} (по 1 из каждой темы)\n"
                f"Максимум: {max_questions} (все вопросы из всех тем)",
                reply_markup=get_question_count_keyboard(min_questions, max_questions)
            )
            await state.update_data(last_bot_message_id=message.message_id)
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await state.clear()

    async def select_question_count(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Обрабатывает выбор количества вопросов"""
        count = int(callback_query.data.split("_")[-1])

        data = await state.get_data()
        min_questions = data.get("min_questions")
        max_questions = data.get("max_questions")

        if count < min_questions or count > max_questions:
            await callback_query.answer(
                f"❌ Количество должно быть от {min_questions} до {max_questions}",
                show_alert=True
            )
            return

        await self._show_exam_confirmation(callback_query, state, count)

    async def request_custom_count(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Запрашивает ввод пользовательского количества вопросов"""
        await state.set_state(CreateExamStates.waiting_for_custom_count)

        data = await state.get_data()
        min_questions = data.get("min_questions")
        max_questions = data.get("max_questions")

        message = await callback_query.message.edit_text(
            f"✏️ <b>Введите количество вопросов</b>\n\n"
            f"Минимум: {min_questions}\n"
            f"Максимум: {max_questions}\n\n"
            f"Введите число от {min_questions} до {max_questions}:",
            reply_markup=get_custom_count_keyboard()
        )
        await state.update_data(last_bot_message_id=message.message_id)
        await callback_query.answer()

    async def process_custom_count(self, message: types.Message, state: FSMContext):
        """Обрабатывает введенное количество вопросов"""
        data = await state.get_data()
        min_questions = data.get("min_questions")
        max_questions = data.get("max_questions")

        try:
            count = int(message.text.strip())

            if count < min_questions or count > max_questions:
                # Удаляем сообщение пользователя
                await message.delete()

                last_bot_message_id = data.get("last_bot_message_id")

                if last_bot_message_id:
                    try:
                        new_message = await message.bot.edit_message_text(
                            chat_id=message.chat.id,
                            message_id=last_bot_message_id,
                            text=f"❌ Количество должно быть от {min_questions} до {max_questions}.\n"
                                 f"Попробуйте еще раз:\n\n"
                                 f"✏️ <b>Введите количество вопросов</b>\n\n"
                                 f"Минимум: {min_questions}\n"
                                 f"Максимум: {max_questions}\n\n"
                                 f"Введите число от {min_questions} до {max_questions}:",
                            reply_markup=get_custom_count_keyboard()
                        )
                        await state.update_data(last_bot_message_id=new_message.message_id)
                    except Exception:
                        new_message = await message.answer(
                            f"❌ Количество должно быть от {min_questions} до {max_questions}.\n"
                            f"Попробуйте еще раз:\n\n"
                            f"✏️ <b>Введите количество вопросов</b>\n\n"
                            f"Минимум: {min_questions}\n"
                            f"Максимум: {max_questions}\n\n"
                            f"Введите число от {min_questions} до {max_questions}:",
                            reply_markup=get_custom_count_keyboard()
                        )
                        await state.update_data(last_bot_message_id=new_message.message_id)
                return

            await state.update_data(total_questions=count)
            await state.set_state(CreateExamStates.confirming)

            # Удаляем сообщение пользователя
            await message.delete()

            # Формируем сообщение с подтверждением
            exam_name = data.get("exam_name")
            exam_description = data.get("exam_description")
            selected_theme_ids = data.get("selected_theme_ids", set())
            available_themes = data.get("available_themes", [])
            selected_themes = [theme for theme in available_themes if theme.id in selected_theme_ids]
            questions_count = data.get("questions_count", {})

            themes_info = "\n".join([
                f"• {theme.name} ({questions_count[theme.id]} вопросов)"
                for theme in selected_themes
            ])

            description_text = f"\n<b>Описание:</b> {exam_description}\n" if exam_description else "\n"

            last_bot_message_id = data.get("last_bot_message_id")

            if last_bot_message_id:
                try:
                    new_message = await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text=f"📝 <b>ПОДТВЕРЖДЕНИЕ СОЗДАНИЯ ЭКЗАМЕНА</b>\n\n"
                             f"<b>Название:</b> {exam_name}\n"
                             f"{description_text}"
                             f"<b>Темы:</b>\n{themes_info}\n\n"
                             f"<b>Количество вопросов:</b> {count}\n\n"
                             f"Все верно?",
                        reply_markup=get_exam_confirm_keyboard()
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
                except Exception:
                    new_message = await message.answer(
                        f"📝 <b>ПОДТВЕРЖДЕНИЕ СОЗДАНИЯ ЭКЗАМЕНА</b>\n\n"
                        f"<b>Название:</b> {exam_name}\n"
                        f"{description_text}"
                        f"<b>Темы:</b>\n{themes_info}\n\n"
                        f"<b>Количество вопросов:</b> {count}\n\n"
                        f"Все верно?",
                        reply_markup=get_exam_confirm_keyboard()
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
            else:
                new_message = await message.answer(
                    f"📝 <b>ПОДТВЕРЖДЕНИЕ СОЗДАНИЯ ЭКЗАМЕНА</b>\n\n"
                    f"<b>Название:</b> {exam_name}\n"
                    f"{description_text}"
                    f"<b>Темы:</b>\n{themes_info}\n\n"
                    f"<b>Количество вопросов:</b> {count}\n\n"
                    f"Все верно?",
                    reply_markup=get_exam_confirm_keyboard()
                )
                await state.update_data(last_bot_message_id=new_message.message_id)
        except ValueError:
            # Удаляем сообщение пользователя
            await message.delete()

            last_bot_message_id = data.get("last_bot_message_id")

            if last_bot_message_id:
                try:
                    new_message = await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text=f"❌ Пожалуйста, введите целое число:\n\n"
                             f"✏️ <b>Введите количество вопросов</b>\n\n"
                             f"Минимум: {min_questions}\n"
                             f"Максимум: {max_questions}\n\n"
                             f"Введите число от {min_questions} до {max_questions}:",
                        reply_markup=get_custom_count_keyboard()
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
                except Exception:
                    new_message = await message.answer(
                        f"❌ Пожалуйста, введите целое число:\n\n"
                        f"✏️ <b>Введите количество вопросов</b>\n\n"
                        f"Минимум: {min_questions}\n"
                        f"Максимум: {max_questions}\n\n"
                        f"Введите число от {min_questions} до {max_questions}:",
                        reply_markup=get_custom_count_keyboard()
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)

    async def _show_exam_confirmation(self, callback_query: types.CallbackQuery, state: FSMContext, count: int):
        """Показывает экран подтверждения создания экзамена"""
        await state.update_data(total_questions=count)
        await state.set_state(CreateExamStates.confirming)

        data = await state.get_data()
        exam_name = data.get("exam_name")
        exam_description = data.get("exam_description")
        selected_theme_ids = data.get("selected_theme_ids", set())
        available_themes = data.get("available_themes", [])
        selected_themes = [theme for theme in available_themes if theme.id in selected_theme_ids]
        questions_count = data.get("questions_count", {})

        themes_info = "\n".join([
            f"• {theme.name} ({questions_count[theme.id]} вопросов)"
            for theme in selected_themes
        ])

        description_text = f"\n<b>Описание:</b> {exam_description}\n" if exam_description else "\n"

        await callback_query.message.edit_text(
            f"📝 <b>ПОДТВЕРЖДЕНИЕ СОЗДАНИЯ ЭКЗАМЕНА</b>\n\n"
            f"<b>Название:</b> {exam_name}\n"
            f"{description_text}"
            f"<b>Темы:</b>\n{themes_info}\n\n"
            f"<b>Количество вопросов:</b> {count}\n\n"
            f"Все верно?",
            reply_markup=get_exam_confirm_keyboard()
        )
        await callback_query.answer()

    async def confirm_exam_creation(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Создает экзамен"""
        data = await state.get_data()

        try:
            exam_variant = self.create_exam_variant_use_case(
                name=data.get("exam_name"),
                theme_ids=list(data.get("selected_theme_ids")),
                total_questions=data.get("total_questions"),
                created_by_user_id=callback_query.from_user.id,
                description=data.get("exam_description")
            )

            await callback_query.message.edit_text(
                f"✅ <b>ЭКЗАМЕН СОЗДАН УСПЕШНО!</b>\n\n"
                f"<b>Название:</b> {exam_variant.name}\n"
                f"<b>ID:</b> {exam_variant.id}\n"
                f"<b>Количество вопросов:</b> {exam_variant.total_questions}\n\n"
                f"Экзамен готов к назначению кандидатам!",
                reply_markup=get_admin_main_menu()
            )
            await state.clear()
            await callback_query.answer("✅ Экзамен создан!")
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                f"❌ <b>ОШИБКА ПРИ СОЗДАНИИ ЭКЗАМЕНА</b>\n\n{error_message}",
                reply_markup=get_admin_main_menu()
            )
            await state.clear()
            await callback_query.answer()

    async def back_to_name(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Возврат к вводу названия экзамена"""
        await state.set_state(CreateExamStates.waiting_for_name)

        data = await state.get_data()
        current_name = data.get("exam_name", "")

        hint_text = f"\n\n<i>Текущее название: {current_name}</i>" if current_name else ""

        message = await callback_query.message.edit_text(
            f"📝 <b>СОЗДАНИЕ ЭКЗАМЕНА</b>\n\n"
            f"Шаг 1 из 4: Введите название экзамена\n\n"
            f"Например: <i>Экзамен по Python для начинающих</i>{hint_text}",
            reply_markup=get_back_to_admin_menu()
        )
        await state.update_data(last_bot_message_id=message.message_id)
        await callback_query.answer()

    async def back_to_description(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Возврат к вводу описания экзамена"""
        await state.set_state(CreateExamStates.waiting_for_description)

        data = await state.get_data()
        current_description = data.get("exam_description")

        hint_text = f"\n\n<i>Текущее описание: {current_description}</i>" if current_description else ""

        message = await callback_query.message.edit_text(
            f"✅ Название сохранено!\n\n"
            f"📝 <b>Шаг 2 из 4:</b> Введите описание экзамена\n\n"
            f"Или отправьте <code>-</code> чтобы пропустить этот шаг{hint_text}",
            reply_markup=get_exam_description_keyboard()
        )
        await state.update_data(last_bot_message_id=message.message_id)
        await callback_query.answer()

    async def back_to_themes(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Возврат к выбору тем"""
        await state.set_state(CreateExamStates.waiting_for_theme_selection)

        data = await state.get_data()
        available_themes = data.get("available_themes", [])
        selected_theme_ids = data.get("selected_theme_ids", set())
        current_page = data.get("themes_page", 0)

        message = await callback_query.message.edit_text(
            "✅ Описание сохранено!\n\n"
            "📚 <b>Шаг 3 из 4:</b> Выберите темы для экзамена\n\n"
            "Нажмите на темы, которые хотите включить в экзамен:",
            reply_markup=get_themes_selection_keyboard(available_themes, selected_theme_ids, page=current_page)
        )
        await state.update_data(last_bot_message_id=message.message_id)
        await callback_query.answer()

    async def back_to_count(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Возврат к выбору количества вопросов"""
        await state.set_state(CreateExamStates.waiting_for_question_count)

        data = await state.get_data()
        min_questions = data.get("min_questions")
        max_questions = data.get("max_questions")
        selected_theme_ids = data.get("selected_theme_ids", set())
        available_themes = data.get("available_themes", [])
        selected_themes = [theme for theme in available_themes if theme.id in selected_theme_ids]

        questions_count = data.get("questions_count", {})

        themes_info = "\n".join([
            f"• {theme.name} ({questions_count[theme.id]} вопросов)"
            for theme in selected_themes
        ])

        message = await callback_query.message.edit_text(
            f"✅ Темы выбраны!\n\n"
            f"📚 <b>Выбранные темы:</b>\n{themes_info}\n\n"
            f"📊 <b>Шаг 4 из 4:</b> Выберите количество вопросов в экзамене\n\n"
            f"Минимум: {min_questions} (по 1 из каждой темы)\n"
            f"Максимум: {max_questions} (все вопросы из всех тем)",
            reply_markup=get_question_count_keyboard(min_questions, max_questions)
        )
        await state.update_data(last_bot_message_id=message.message_id)
        await callback_query.answer()

    # Обработчики управления пользователями
    async def show_users_list(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает список всех пользователей"""
        await state.clear()

        try:
            users = self.get_all_users_use_case()

            if not users:
                await callback_query.message.edit_text(
                    "❌ В системе пока нет пользователей.",
                    reply_markup=get_admin_main_menu()
                )
                await callback_query.answer()
                return

            # Сортируем пользователей: сначала администраторы, потом работники, потом кандидаты
            role_order = {UserRole.ADMIN: 0, UserRole.EMPLOYEE: 1, UserRole.CANDIDATE: 2}
            users_sorted = sorted(users, key=lambda u: (role_order.get(u.role, 3), u.name))

            await callback_query.message.edit_text(
                f"👥 <b>УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ</b>\n\n"
                f"Всего пользователей: {len(users_sorted)}\n\n"
                f"Выберите пользователя для управления:\n"
                f"🛡️ - Супер-администратор (защищен от изменений)",
                reply_markup=get_users_list_keyboard(users_sorted, page=0)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def show_users_page(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает определенную страницу списка пользователей"""
        page = int(callback_query.data.split("_")[-1])

        try:
            users = self.get_all_users_use_case()
            role_order = {UserRole.ADMIN: 0, UserRole.EMPLOYEE: 1, UserRole.CANDIDATE: 2}
            users_sorted = sorted(users, key=lambda u: (role_order.get(u.role, 3), u.name))

            await callback_query.message.edit_text(
                f"👥 <b>УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ</b>\n\n"
                f"Всего пользователей: {len(users_sorted)}\n\n"
                f"Выберите пользователя для управления:\n"
                f"🛡️ - Супер-администратор (защищен от изменений)",
                reply_markup=get_users_list_keyboard(users_sorted, page=page)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def show_user_details(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает детали конкретного пользователя"""
        telegram_id = int(callback_query.data.split("_")[-1])

        try:
            user = self.get_user_by_id_use_case(telegram_id)

            if user is None:
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Определяем роль на русском
            role_names = {
                UserRole.ADMIN: "👑 Администратор",
                UserRole.EMPLOYEE: "👔 Работник",
                UserRole.CANDIDATE: "👤 Кандидат"
            }

            is_super_admin = telegram_id in SUPER_ADMIN_IDS
            super_admin_text = "\n🛡️ <b>Статус:</b> Супер-администратор (защищен от изменений)\n" if is_super_admin else ""

            await callback_query.message.edit_text(
                f"👤 <b>ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ</b>\n\n"
                f"<b>Имя:</b> {user.name}\n"
                f"<b>Telegram ID:</b> <code>{user.telegram_id}</code>\n"
                f"<b>Роль:</b> {role_names.get(user.role, user.role.value)}\n"
                f"{super_admin_text}"
                f"<b>Создан:</b> {user.created_at.strftime('%d.%m.%Y %H:%M')}\n"
                f"<b>Активен до:</b> {user.active_until.strftime('%d.%m.%Y %H:%M')}\n\n"
                f"Выберите действие:",
                reply_markup=get_user_management_keyboard(telegram_id, user.role)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def request_change_role(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Запрашивает подтверждение смены роли пользователя"""
        parts = callback_query.data.split("_")
        telegram_id = int(parts[3])
        new_role = UserRole(parts[4])

        try:
            user = self.get_user_by_id_use_case(telegram_id)

            if user is None:
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Проверка на супер-админа
            if telegram_id in SUPER_ADMIN_IDS:
                await callback_query.answer("❌ Невозможно изменить роль супер-администратора!", show_alert=True)
                return

            role_names = {
                UserRole.ADMIN: "Администратор 👑",
                UserRole.EMPLOYEE: "Работник 👔",
                UserRole.CANDIDATE: "Кандидат 👤"
            }

            current_role_name = role_names.get(user.role, user.role.value)
            new_role_name = role_names.get(new_role, new_role.value)

            await callback_query.message.edit_text(
                f"⚠️ <b>ПОДТВЕРЖДЕНИЕ ИЗМЕНЕНИЯ РОЛИ</b>\n\n"
                f"<b>Пользователь:</b> {user.name}\n"
                f"<b>Текущая роль:</b> {current_role_name}\n"
                f"<b>Новая роль:</b> {new_role_name}\n\n"
                f"Вы уверены?",
                reply_markup=get_confirm_user_action_keyboard("change_role", telegram_id, new_role.value)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def request_delete_user(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Запрашивает подтверждение удаления пользователя"""
        telegram_id = int(callback_query.data.split("_")[-1])

        try:
            user = self.get_user_by_id_use_case(telegram_id)

            if user is None:
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Проверка на супер-админа
            if telegram_id in SUPER_ADMIN_IDS:
                await callback_query.answer("❌ Невозможно удалить супер-администратора!", show_alert=True)
                return

            role_names = {
                UserRole.ADMIN: "Администратор 👑",
                UserRole.EMPLOYEE: "Работник 👔",
                UserRole.CANDIDATE: "Кандидат 👤"
            }

            await callback_query.message.edit_text(
                f"⚠️ <b>ПОДТВЕРЖДЕНИЕ УДАЛЕНИЯ ПОЛЬЗОВАТЕЛЯ</b>\n\n"
                f"<b>Пользователь:</b> {user.name}\n"
                f"<b>Telegram ID:</b> <code>{user.telegram_id}</code>\n"
                f"<b>Роль:</b> {role_names.get(user.role, user.role.value)}\n\n"
                f"❗️ <b>ВНИМАНИЕ!</b> Это действие нельзя отменить!\n"
                f"Все данные пользователя будут удалены.\n\n"
                f"Вы уверены?",
                reply_markup=get_confirm_user_action_keyboard("delete_user", telegram_id)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def confirm_user_action(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Подтверждает и выполняет действие с пользователем"""
        parts = callback_query.data.split("_")
        action = parts[2]  # change_role или delete_user

        if action == "change" and parts[3] == "role":
            # Обрабатываем изменение роли
            telegram_id = int(parts[4])
            new_role = UserRole(parts[5]) if len(parts) > 5 else None

            if new_role is None:
                await callback_query.answer("❌ Ошибка: не указана новая роль", show_alert=True)
                return

            try:
                updated_user = self.update_user_role_use_case(telegram_id, new_role)

                role_names = {
                    UserRole.ADMIN: "Администратор 👑",
                    UserRole.EMPLOYEE: "Работник 👔",
                    UserRole.CANDIDATE: "Кандидат 👤"
                }

                await callback_query.message.edit_text(
                    f"✅ <b>РОЛЬ УСПЕШНО ИЗМЕНЕНА</b>\n\n"
                    f"<b>Пользователь:</b> {updated_user.name}\n"
                    f"<b>Новая роль:</b> {role_names.get(new_role, new_role.value)}\n\n"
                    f"Изменения вступили в силу.",
                    reply_markup=get_user_management_keyboard(telegram_id, new_role)
                )
                await callback_query.answer("✅ Роль изменена!")
            except Exception as e:
                error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
                await callback_query.message.edit_text(
                    f"❌ <b>ОШИБКА ПРИ ИЗМЕНЕНИИ РОЛИ</b>\n\n{error_message}",
                    reply_markup=get_admin_main_menu()
                )
                await callback_query.answer()

        elif action == "delete" and parts[3] == "user":
            # Обрабатываем удаление пользователя
            telegram_id = int(parts[4])

            try:
                user = self.get_user_by_id_use_case(telegram_id)
                if user:
                    user_name = user.name
                    self.delete_user_use_case(telegram_id)

                    await callback_query.message.edit_text(
                        f"✅ <b>ПОЛЬЗОВАТЕЛЬ УСПЕШНО УДАЛЕН</b>\n\n"
                        f"<b>Имя:</b> {user_name}\n"
                        f"<b>Telegram ID:</b> <code>{telegram_id}</code>\n\n"
                        f"Все данные пользователя были удалены из системы.",
                        reply_markup=get_back_to_admin_menu()
                    )
                    await callback_query.answer("✅ Пользователь удален!")
                else:
                    await callback_query.answer("❌ Пользователь не найден", show_alert=True)
            except Exception as e:
                error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
                await callback_query.message.edit_text(
                    f"❌ <b>ОШИБКА ПРИ УДАЛЕНИИ ПОЛЬЗОВАТЕЛЯ</b>\n\n{error_message}",
                    reply_markup=get_admin_main_menu()
                )
                await callback_query.answer()
        else:
            await callback_query.answer("❌ Неизвестное действие", show_alert=True)

    # Обработчики назначения экзаменов
    async def start_assign_exam(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Начинает процесс назначения экзамена"""
        await state.clear()

        try:
            exams = self.get_all_exam_variants_use_case()

            if not exams:
                await callback_query.message.edit_text(
                    "❌ В системе пока нет ни одного экзамена.\n"
                    "Сначала необходимо создать экзамен.",
                    reply_markup=get_admin_main_menu()
                )
                await callback_query.answer()
                return

            await callback_query.message.edit_text(
                f"📋 <b>НАЗНАЧЕНИЕ ЭКЗАМЕНА</b>\n\n"
                f"Всего экзаменов: {len(exams)}\n\n"
                f"Выберите экзамен для назначения:",
                reply_markup=get_exam_variants_list_keyboard(exams, page=0)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def show_exams_page(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает определенную страницу списка экзаменов"""
        page = int(callback_query.data.split("_")[-1])

        try:
            exams = self.get_all_exam_variants_use_case()

            await callback_query.message.edit_text(
                f"📋 <b>НАЗНАЧЕНИЕ ЭКЗАМЕНА</b>\n\n"
                f"Всего экзаменов: {len(exams)}\n\n"
                f"Выберите экзамен для назначения:",
                reply_markup=get_exam_variants_list_keyboard(exams, page=page)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def select_exam_for_assignment(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Выбирает экзамен и показывает список кандидатов и работников"""
        exam_id = int(callback_query.data.split("_")[-1])

        try:
            # Получаем всех пользователей и фильтруем кандидатов и работников
            all_users = self.get_all_users_use_case()
            eligible_users = [user for user in all_users if user.role in [UserRole.CANDIDATE, UserRole.EMPLOYEE]]

            if not eligible_users:
                await callback_query.answer(
                    "❌ В системе пока нет пользователей для назначения экзамена!",
                    show_alert=True
                )
                return

            # Сохраняем ID экзамена в состоянии
            await state.update_data(selected_exam_id=exam_id)

            await callback_query.message.edit_text(
                f"👥 <b>ВЫБОР ПОЛЬЗОВАТЕЛЯ</b>\n\n"
                f"Всего доступных пользователей: {len(eligible_users)}\n\n"
                f"Выберите пользователя для назначения экзамена:",
                reply_markup=get_candidates_list_keyboard(eligible_users, exam_id, page=0)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def show_candidates_page(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает определенную страницу списка пользователей"""
        parts = callback_query.data.split("_")
        page = int(parts[3])
        exam_id = int(parts[5])

        try:
            all_users = self.get_all_users_use_case()
            eligible_users = [user for user in all_users if user.role in [UserRole.CANDIDATE, UserRole.EMPLOYEE]]

            await callback_query.message.edit_text(
                f"👥 <b>ВЫБОР ПОЛЬЗОВАТЕЛЯ</b>\n\n"
                f"Всего доступных пользователей: {len(eligible_users)}\n\n"
                f"Выберите пользователя для назначения экзамена:",
                reply_markup=get_candidates_list_keyboard(eligible_users, exam_id, page=page)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def select_candidate_for_assignment(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает выбор срока выполнения экзамена"""
        parts = callback_query.data.split("_")
        candidate_id = int(parts[3])
        exam_id = int(parts[5])

        try:
            candidate = self.get_user_by_id_use_case(candidate_id)
            exams = self.get_all_exam_variants_use_case()
            exam = next((e for e in exams if e.id == exam_id), None)

            if candidate is None or exam is None:
                await callback_query.answer("❌ Ошибка: пользователь или экзамен не найден", show_alert=True)
                return

            # Определяем текст роли
            role_text = "Кандидат" if candidate.role == UserRole.CANDIDATE else "Работник"
            role_icon = "👤" if candidate.role == UserRole.CANDIDATE else "👔"

            # Сохраняем выбор в состоянии
            await state.update_data(
                selected_candidate_id=candidate_id,
                selected_exam_id=exam_id
            )
            await state.set_state(AssignExamStates.selecting_deadline)

            await callback_query.message.edit_text(
                f"⏰ <b>ВЫБОР СРОКА ВЫПОЛНЕНИЯ</b>\n\n"
                f"<b>Экзамен:</b> {exam.name}\n"
                f"<b>Вопросов:</b> {exam.total_questions}\n\n"
                f"{role_icon} <b>{role_text}:</b> {candidate.name}\n\n"
                f"Выберите срок для выполнения экзамена:",
                reply_markup=get_exam_deadline_keyboard(candidate_id, exam_id)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def select_deadline(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Обрабатывает выбор срока выполнения экзамена"""
        parts = callback_query.data.split("_")
        deadline_type = parts[2]  # 1, 3, 7, unlimited, custom
        candidate_id = int(parts[3])
        exam_id = int(parts[5])

        try:
            if deadline_type == "custom":
                # Запрашиваем ввод пользовательского числа дней
                await state.set_state(AssignExamStates.waiting_for_custom_deadline)
                await state.update_data(
                    selected_candidate_id=candidate_id,
                    selected_exam_id=exam_id
                )

                candidate = self.get_user_by_id_use_case(candidate_id)
                exams = self.get_all_exam_variants_use_case()
                exam = next((e for e in exams if e.id == exam_id), None)

                role_text = "Кандидат" if candidate.role == UserRole.CANDIDATE else "Работник"
                role_icon = "👤" if candidate.role == UserRole.CANDIDATE else "👔"

                message = await callback_query.message.edit_text(
                    f"✏️ <b>ВВЕДИТЕ КОЛИЧЕСТВО ДНЕЙ</b>\n\n"
                    f"<b>Экзамен:</b> {exam.name}\n"
                    f"{role_icon} <b>{role_text}:</b> {candidate.name}\n\n"
                    f"Введите количество дней для выполнения экзамена\n"
                    f"(число от 1 до 365, или 0 для бессрочного):",
                    reply_markup=get_back_to_deadline_keyboard(candidate_id, exam_id)
                )
                await state.update_data(last_bot_message_id=message.message_id)
                await callback_query.answer()
            else:
                # Устанавливаем выбранный срок
                if deadline_type == "unlimited":
                    deadline_days = None
                else:
                    deadline_days = int(deadline_type)

                await state.update_data(
                    selected_candidate_id=candidate_id,
                    selected_exam_id=exam_id,
                    deadline_days=deadline_days
                )

                # Показываем подтверждение
                await self._show_assignment_confirmation(callback_query, state, candidate_id, exam_id, deadline_days)
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def process_custom_deadline(self, message: types.Message, state: FSMContext):
        """Обрабатывает ввод пользовательского количества дней"""
        data = await state.get_data()
        candidate_id = data.get("selected_candidate_id")
        exam_id = data.get("selected_exam_id")
        last_bot_message_id = data.get("last_bot_message_id")

        try:
            days = int(message.text.strip())

            if days < 0 or days > 365:
                # Удаляем сообщение пользователя
                await message.delete()

                # Обновляем предыдущее сообщение бота
                if last_bot_message_id:
                    try:
                        await message.bot.edit_message_text(
                            chat_id=message.chat.id,
                            message_id=last_bot_message_id,
                            text=f"❌ Количество дней должно быть от 0 до 365.\n"
                                 f"Попробуйте еще раз:\n\n"
                                 f"✏️ <b>ВВЕДИТЕ КОЛИЧЕСТВО ДНЕЙ</b>\n\n"
                                 f"Введите количество дней для выполнения экзамена\n"
                                 f"(число от 1 до 365, или 0 для бессрочного):",
                            reply_markup=get_back_to_deadline_keyboard(candidate_id, exam_id)
                        )
                    except Exception:
                        new_message = await message.answer(
                            f"❌ Количество дней должно быть от 0 до 365.\n"
                            f"Попробуйте еще раз:",
                            reply_markup=get_back_to_deadline_keyboard(candidate_id, exam_id)
                        )
                        await state.update_data(last_bot_message_id=new_message.message_id)
                return

            deadline_days = None if days == 0 else days
            await state.update_data(deadline_days=deadline_days)

            # Удаляем сообщение пользователя
            await message.delete()

            # Получаем данные для подтверждения
            candidate = self.get_user_by_id_use_case(candidate_id)
            exams = self.get_all_exam_variants_use_case()
            exam = next((e for e in exams if e.id == exam_id), None)

            if candidate is None or exam is None:
                await message.answer("❌ Ошибка: пользователь или экзамен не найден")
                return

            role_text = "Кандидат" if candidate.role == UserRole.CANDIDATE else "Работник"
            role_icon = "👤" if candidate.role == UserRole.CANDIDATE else "👔"

            if deadline_days is None:
                deadline_text = "♾️ Бессрочно"
            else:
                deadline_text = f"{deadline_days} {'день' if deadline_days == 1 else 'дня' if 1 < deadline_days < 5 else 'дней'}"

            # Обновляем или создаем сообщение с подтверждением
            if last_bot_message_id:
                try:
                    await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text=f"📋 <b>ПОДТВЕРЖДЕНИЕ НАЗНАЧЕНИЯ ЭКЗАМЕНА</b>\n\n"
                             f"<b>Экзамен:</b> {exam.name}\n"
                             f"<b>Вопросов:</b> {exam.total_questions}\n\n"
                             f"{role_icon} <b>{role_text}:</b> {candidate.name}\n"
                             f"<b>Telegram ID:</b> <code>{candidate.telegram_id}</code>\n\n"
                             f"<b>Срок выполнения:</b> {deadline_text}\n\n"
                             f"После назначения пользователь получит уведомление.\n\n"
                             f"Подтвердить назначение?",
                        reply_markup=get_exam_assignment_confirm_keyboard(candidate_id, exam_id)
                    )
                except Exception:
                    await message.answer(
                        f"📋 <b>ПОДТВЕРЖДЕНИЕ НАЗНАЧЕНИЯ ЭКЗАМЕНА</b>\n\n"
                        f"<b>Экзамен:</b> {exam.name}\n"
                        f"<b>Вопросов:</b> {exam.total_questions}\n\n"
                        f"{role_icon} <b>{role_text}:</b> {candidate.name}\n"
                        f"<b>Telegram ID:</b> <code>{candidate.telegram_id}</code>\n\n"
                        f"<b>Срок выполнения:</b> {deadline_text}\n\n"
                        f"После назначения пользователь получит уведомление.\n\n"
                        f"Подтвердить назначение?",
                        reply_markup=get_exam_assignment_confirm_keyboard(candidate_id, exam_id)
                    )
            else:
                await message.answer(
                    f"📋 <b>ПОДТВЕРЖДЕНИЕ НАЗНАЧЕНИЯ ЭКЗАМЕНА</b>\n\n"
                    f"<b>Экзамен:</b> {exam.name}\n"
                    f"<b>Вопросов:</b> {exam.total_questions}\n\n"
                    f"{role_icon} <b>{role_text}:</b> {candidate.name}\n"
                    f"<b>Telegram ID:</b> <code>{candidate.telegram_id}</code>\n\n"
                    f"<b>Срок выполнения:</b> {deadline_text}\n\n"
                    f"После назначения пользователь получит уведомление.\n\n"
                    f"Подтвердить назначение?",
                    reply_markup=get_exam_assignment_confirm_keyboard(candidate_id, exam_id)
                )
        except ValueError:
            # Удаляем сообщение пользователя
            await message.delete()

            # Обновляем предыдущее сообщение бота
            if last_bot_message_id:
                try:
                    await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=last_bot_message_id,
                        text=f"❌ Пожалуйста, введите целое число:\n\n"
                             f"✏️ <b>ВВЕДИТЕ КОЛИЧЕСТВО ДНЕЙ</b>\n\n"
                             f"Введите количество дней для выполнения экзамена\n"
                             f"(число от 1 до 365, или 0 для бессрочного):",
                        reply_markup=get_back_to_deadline_keyboard(candidate_id, exam_id)
                    )
                except Exception:
                    new_message = await message.answer(
                        f"❌ Пожалуйста, введите целое число:",
                        reply_markup=get_back_to_deadline_keyboard(candidate_id, exam_id)
                    )
                    await state.update_data(last_bot_message_id=new_message.message_id)
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await message.answer(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await state.clear()

    async def _show_assignment_confirmation(self, callback_query: types.CallbackQuery, state: FSMContext, candidate_id: int, exam_id: int, deadline_days: int | None):
        """Показывает подтверждение назначения экзамена"""
        try:
            candidate = self.get_user_by_id_use_case(candidate_id)
            exams = self.get_all_exam_variants_use_case()
            exam = next((e for e in exams if e.id == exam_id), None)

            if candidate is None or exam is None:
                await callback_query.answer("❌ Ошибка: пользователь или экзамен не найден", show_alert=True)
                return

            role_text = "Кандидат" if candidate.role == UserRole.CANDIDATE else "Работник"
            role_icon = "👤" if candidate.role == UserRole.CANDIDATE else "👔"

            if deadline_days is None:
                deadline_text = "♾️ Бессрочно"
            else:
                deadline_text = f"{deadline_days} {'день' if deadline_days == 1 else 'дня' if 1 < deadline_days < 5 else 'дней'}"

            await callback_query.message.edit_text(
                f"📋 <b>ПОДТВЕРЖДЕНИЕ НАЗНАЧЕНИЯ ЭКЗАМЕНА</b>\n\n"
                f"<b>Экзамен:</b> {exam.name}\n"
                f"<b>Вопросов:</b> {exam.total_questions}\n\n"
                f"{role_icon} <b>{role_text}:</b> {candidate.name}\n"
                f"<b>Telegram ID:</b> <code>{candidate.telegram_id}</code>\n\n"
                f"<b>Срок выполнения:</b> {deadline_text}\n\n"
                f"После назначения пользователь получит уведомление.\n\n"
                f"Подтвердить назначение?",
                reply_markup=get_exam_assignment_confirm_keyboard(candidate_id, exam_id)
            )
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )

    async def confirm_exam_assignment(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Подтверждает и выполняет назначение экзамена"""
        parts = callback_query.data.split("_")
        candidate_id = int(parts[3])
        exam_id = int(parts[5])

        try:
            # Получаем срок из состояния
            data = await state.get_data()
            deadline_days = data.get("deadline_days", 7)  # По умолчанию 7 дней, если не указано

            # Назначаем экзамен
            assignment = self.assign_exam_use_case(
                exam_variant_id=exam_id,
                assigned_to_user_id=candidate_id,
                assigned_by_user_id=callback_query.from_user.id,
                deadline_days=deadline_days
            )

            # Получаем данные для уведомления
            candidate = self.get_user_by_id_use_case(candidate_id)
            exams = self.get_all_exam_variants_use_case()
            exam = next((e for e in exams if e.id == exam_id), None)

            # Определяем текст роли
            role_text = "Кандидат" if candidate.role == UserRole.CANDIDATE else "Работник"
            role_icon = "👤" if candidate.role == UserRole.CANDIDATE else "👔"

            # Формируем текст срока
            if deadline_days is None:
                deadline_text = "♾️ Бессрочно"
                deadline_notification = "Срок не ограничен"
            else:
                deadline_text = f"{deadline_days} {'день' if deadline_days == 1 else 'дня' if 1 < deadline_days < 5 else 'дней'}"
                deadline_notification = f"до {assignment.deadline.strftime('%d.%m.%Y %H:%M')}"

            # Отправляем уведомление пользователю
            try:
                bot: Bot = callback_query.bot

                # Выбираем правильную клавиатуру в зависимости от роли
                notification_keyboard = get_notification_keyboard() if candidate.role == UserRole.CANDIDATE else get_employee_notification_keyboard()

                await bot.send_message(
                    chat_id=candidate_id,
                    text=(
                        f"📋 <b>ВАМ НАЗНАЧЕН НОВЫЙ ЭКЗАМЕН!</b>\n\n"
                        f"<b>Экзамен:</b> {exam.name}\n"
                        f"<b>Количество вопросов:</b> {exam.total_questions}\n"
                        f"<b>Срок выполнения:</b> {deadline_notification}\n\n"
                        f"Нажмите кнопку ниже, чтобы перейти в меню и начать прохождение экзамена."
                    ),
                    reply_markup=notification_keyboard
                )
            except Exception as notification_error:
                logger.warning(f"Не удалось отправить уведомление пользователю {candidate_id}: {notification_error}")

            # Формируем текст результата
            if deadline_days is None:
                result_deadline_text = "Бессрочно"
            else:
                result_deadline_text = f"до {assignment.deadline.strftime('%d.%m.%Y %H:%M')}"

            await callback_query.message.edit_text(
                f"✅ <b>ЭКЗАМЕН УСПЕШНО НАЗНАЧЕН!</b>\n\n"
                f"<b>Экзамен:</b> {exam.name}\n"
                f"{role_icon} <b>{role_text}:</b> {candidate.name}\n"
                f"<b>Срок выполнения:</b> {result_deadline_text}\n\n"
                f"Пользователь получил уведомление о назначении.",
                reply_markup=get_back_to_admin_menu()
            )
            await callback_query.answer("✅ Экзамен назначен!")
            await state.clear()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                f"❌ <b>ОШИБКА ПРИ НАЗНАЧЕНИИ ЭКЗАМЕНА</b>\n\n{error_message}",
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()
            await state.clear()

    # Обработчики статистики пользователей
    async def show_user_statistics(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает статистику по пользователю"""
        telegram_id = int(callback_query.data.split("_")[-1])

        try:
            user = self.get_user_by_id_use_case(telegram_id)
            if user is None:
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Получаем статистику
            statistics = self.get_user_statistics_use_case(telegram_id)

            # Определяем роль на русском
            role_names = {
                UserRole.ADMIN: "👑 Администратор",
                UserRole.EMPLOYEE: "👔 Работник",
                UserRole.CANDIDATE: "👤 Кандидат"
            }

            # Формируем текст статистики
            if statistics.total_assignments == 0:
                stats_text = "Пользователю еще не назначено ни одного экзамена."
                keyboard = get_user_management_keyboard(telegram_id, user.role)
            else:
                avg_score_text = f"{statistics.average_score}%" if statistics.average_score is not None else "N/A"

                stats_text = (
                    f"📊 <b>СТАТИСТИКА ПОЛЬЗОВАТЕЛЯ</b>\n\n"
                    f"<b>Имя:</b> {user.name}\n"
                    f"<b>Роль:</b> {role_names.get(user.role, user.role.value)}\n\n"
                    f"<b>Всего назначений:</b> {statistics.total_assignments}\n"
                    f"✅ Завершено: {statistics.completed_assignments}\n"
                    f"▶️ В процессе: {statistics.in_progress_assignments}\n"
                    f"⏳ Ожидает: {statistics.pending_assignments}\n"
                    f"⏰ Просрочено: {statistics.expired_assignments}\n\n"
                    f"<b>Средний балл:</b> {avg_score_text}\n\n"
                    f"Нажмите на экзамен для просмотра деталей:"
                )
                keyboard = get_user_statistics_keyboard(telegram_id, statistics.assignments_details, page=0)

            await callback_query.message.edit_text(
                stats_text,
                reply_markup=keyboard
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def show_statistics_page(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает определенную страницу статистики"""
        parts = callback_query.data.split("_")
        telegram_id = int(parts[3])
        page = int(parts[4])

        try:
            user = self.get_user_by_id_use_case(telegram_id)
            if user is None:
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Получаем статистику
            statistics = self.get_user_statistics_use_case(telegram_id)

            # Определяем роль на русском
            role_names = {
                UserRole.ADMIN: "👑 Администратор",
                UserRole.EMPLOYEE: "👔 Работник",
                UserRole.CANDIDATE: "👤 Кандидат"
            }

            avg_score_text = f"{statistics.average_score}%" if statistics.average_score is not None else "N/A"

            stats_text = (
                f"📊 <b>СТАТИСТИКА ПОЛЬЗОВАТЕЛЯ</b>\n\n"
                f"<b>Имя:</b> {user.name}\n"
                f"<b>Роль:</b> {role_names.get(user.role, user.role.value)}\n\n"
                f"<b>Всего назначений:</b> {statistics.total_assignments}\n"
                f"✅ Завершено: {statistics.completed_assignments}\n"
                f"▶️ В процессе: {statistics.in_progress_assignments}\n"
                f"⏳ Ожидает: {statistics.pending_assignments}\n"
                f"⏰ Просрочено: {statistics.expired_assignments}\n\n"
                f"<b>Средний балл:</b> {avg_score_text}\n\n"
                f"Нажмите на экзамен для просмотра деталей:"
            )

            await callback_query.message.edit_text(
                stats_text,
                reply_markup=get_user_statistics_keyboard(telegram_id, statistics.assignments_details, page=page)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()

    async def show_assignment_details(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает детали конкретного назначения экзамена"""
        assignment_id = int(callback_query.data.split("_")[-1])
        await self._display_assignment_details(callback_query, assignment_id, page=0)

    async def show_assignment_page(self, callback_query: types.CallbackQuery, state: FSMContext):
        """Показывает определенную страницу детальной статистики"""
        parts = callback_query.data.split("_")
        assignment_id = int(parts[3])
        telegram_id = int(parts[4])
        page = int(parts[5])
        await self._display_assignment_details(callback_query, assignment_id, page=page)

    async def _display_assignment_details(self, callback_query: types.CallbackQuery, assignment_id: int, page: int = 0):
        """Внутренний метод для отображения детальной статистики с пагинацией"""
        QUESTIONS_PER_PAGE = 5  # Показываем по 5 вопросов на странице

        try:
            # Получаем детальную информацию о назначении
            details = self.get_assignment_details_use_case(assignment_id)

            if not details:
                await callback_query.answer("❌ Назначение не найдено", show_alert=True)
                return

            assignment = details.assignment

            # Получаем информацию о пользователе для кнопки "Назад"
            user = self.get_user_by_id_use_case(assignment.assigned_to_user_id)
            if not user:
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Определяем эмодзи и текст статуса
            status_info = {
                'pending': ('⏳', 'Ожидает начала'),
                'in_progress': ('▶️', 'В процессе'),
                'completed': ('✅', 'Завершен'),
                'expired': ('⏰', 'Просрочен')
            }
            status_emoji, status_text = status_info.get(assignment.status.value, ('❓', 'Неизвестный'))

            # Формируем основную информацию
            text = (
                f"📊 <b>ДЕТАЛЬНАЯ СТАТИСТИКА</b>\n\n"
                f"<b>Экзамен:</b> {details.exam_name}\n"
            )

            if details.exam_description:
                text += f"<b>Описание:</b> {details.exam_description[:100]}{'...' if len(details.exam_description) > 100 else ''}\n"

            if details.themes:
                text += f"<b>Темы:</b> {', '.join(details.themes[:3])}{'...' if len(details.themes) > 3 else ''}\n"

            text += (
                f"\n{status_emoji} <b>Статус:</b> {status_text}\n"
                f"<b>Назначен:</b> {assignment.assigned_at.strftime('%d.%m.%Y %H:%M')}\n"
                f"<b>Дедлайн:</b> {assignment.deadline.strftime('%d.%m.%Y %H:%M')}\n"
            )

            if assignment.started_at:
                text += f"<b>Начат:</b> {assignment.started_at.strftime('%d.%m.%Y %H:%M')}\n"

            if assignment.completed_at:
                text += f"<b>Завершен:</b> {assignment.completed_at.strftime('%d.%m.%Y %H:%M')}\n"

            # Информация о результатах
            if assignment.score is not None and assignment.max_score is not None:
                percentage = round((assignment.score / assignment.max_score * 100), 2)
                text += (
                    f"\n<b>📈 РЕЗУЛЬТАТЫ:</b>\n"
                    f"<b>Балл:</b> {assignment.score} из {assignment.max_score}\n"
                    f"<b>Процент:</b> {percentage}%\n"
                )

            # Детали сессий
            total_pages = 1
            if details.sessions:
                for session in details.sessions:
                    text += (
                        f"\n<b>📝 ДЕТАЛИ ПРОХОЖДЕНИЯ:</b>\n"
                        f"<b>Всего вопросов:</b> {session['total_questions']}\n"
                        f"<b>Отвечено:</b> {session['answered']}\n"
                        f"✅ Правильно: {session['correct']}\n"
                        f"❌ Неправильно: {session['incorrect']}\n"
                        f"⏭ Пропущено: {session['skipped']}\n"
                    )

                    if session['total_time_seconds'] > 0:
                        total_minutes = session['total_time_seconds'] // 60
                        total_seconds = session['total_time_seconds'] % 60
                        avg_seconds = session['average_time_seconds']
                        text += (
                            f"<b>⏱ Время:</b> {total_minutes}м {total_seconds}с\n"
                            f"<b>Среднее на вопрос:</b> {avg_seconds}с\n"
                        )

                    # Детали по вопросам с пагинацией
                    if session['question_details']:
                        total_questions = len(session['question_details'])
                        total_pages = (total_questions + QUESTIONS_PER_PAGE - 1) // QUESTIONS_PER_PAGE

                        start_idx = page * QUESTIONS_PER_PAGE
                        end_idx = min(start_idx + QUESTIONS_PER_PAGE, total_questions)

                        text += f"\n<b>🔍 ОТВЕТЫ НА ВОПРОСЫ ({start_idx + 1}-{end_idx} из {total_questions}):</b>\n\n"

                        for q in session['question_details'][start_idx:end_idx]:
                            result_emoji = "✅" if q['is_correct'] else ("❌" if q['selected_answer'] != 'Пропущен' else "⏭")

                            text += (
                                f"{result_emoji} <b>Вопрос {q['question_order']}:</b>\n"
                                f"<i>{q['question_text']}</i>\n"
                                f"<b>Тема:</b> {q['theme']}\n\n"
                            )

                            # Показываем выбранный ответ
                            if q['selected_answer'] == 'Пропущен':
                                text += f"⏭ <b>Пропущен</b>\n"
                            else:
                                answer_marker = "✅" if q['is_correct'] else "❌"
                                text += f"{answer_marker} <b>Ваш ответ:</b> {q['selected_answer']}\n"

                            # Если неправильно, показываем правильный ответ
                            if not q['is_correct'] and q['selected_answer'] != 'Пропущен':
                                text += f"✅ <b>Правильный ответ:</b> {q['correct_answer']}\n"

                            text += f"⏱ <b>Время:</b> {q['time_spent']}с\n\n"

            await callback_query.message.edit_text(
                text,
                reply_markup=get_assignment_details_keyboard(user.telegram_id, assignment_id, page, total_pages)
            )
            await callback_query.answer()

        except Exception as e:
            logger.error(f"Ошибка при получении деталей назначения {assignment_id}: {e}", exc_info=True)
            error_message = ErrorHandler.format_error_for_user(e, UserRole.ADMIN)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_admin_main_menu()
            )
            await callback_query.answer()


