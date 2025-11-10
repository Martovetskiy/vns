from aiogram import Router, types, F
import logging
from datetime import datetime, UTC
import random

from src.application.usecase.get_exam_assignment_by_id_use_case import GetExamAssignmentByIdUseCase
from src.application.usecase.get_user_exam_assignments_use_case import GetUserExamAssignmentsUseCase
from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.application.usecase.get_all_exam_variants_use_case import GetAllExamVariantsUseCase
from src.application.usecase.start_exam_use_case import StartExamUseCase
from src.application.usecase.get_active_exam_session_use_case import GetActiveExamSessionUseCase
from src.application.usecase.get_current_exam_question_use_case import GetCurrentExamQuestionUseCase
from src.application.usecase.answer_exam_question_use_case import AnswerExamQuestionUseCase
from src.application.usecase.complete_exam_use_case import CompleteExamUseCase
from src.application.usecase.get_exam_question_count_use_case import GetExamQuestionCountUseCase
from src.application.usecase.get_user_settings_use_case import GetUserSettingsUseCase
from src.application.usecase.update_learning_mode_use_case import UpdateLearningModeUseCase
from src.domain.entity.user import UserRole
from src.presentation.handler.keyboard.employee_keyboard import (
    get_employee_main_menu,
    get_back_to_employee_menu,
    get_employee_exams_list_keyboard,
    get_employee_exam_details_keyboard,
    get_exam_question_keyboard,
    get_exam_completion_keyboard,
    get_employee_all_exams_keyboard,
    get_employee_free_exam_details_keyboard,
    get_employee_settings_keyboard,
    get_learning_mode_next_question_keyboard
)
from src.presentation.handler.error_handler import ErrorHandler

logger = logging.getLogger(__name__)

# 🎨 КОНСТАНТЫ ДЛЯ ИЗОБРАЖЕНИЙ И БАННЕРОВ
MAIN_MENU_IMAGE = "https://i.imgur.com/example1.jpg"  # Главное меню
PROFILE_IMAGE = "https://i.imgur.com/example2.jpg"  # Профиль
EXAM_LIST_IMAGE = "https://i.imgur.com/example3.jpg"  # Список экзаменов
EXAM_DETAILS_IMAGE = "https://i.imgur.com/example4.jpg"  # Детали экзамена
QUESTION_IMAGE = "https://i.imgur.com/example5.jpg"  # Вопрос
SETTINGS_IMAGE = "https://i.imgur.com/example6.jpg"  # Настройки
SUCCESS_IMAGE = "https://i.imgur.com/example7.jpg"  # Успех
LEARNING_MODE_IMAGE = "https://i.imgur.com/example8.jpg"  # Режим заучивания


class EmployeeHandler:
    def __init__(
            self,
            get_user_by_id_use_case: GetUserByIdUseCase,
            get_user_exam_assignments_use_case: GetUserExamAssignmentsUseCase,
            get_exam_assignment_by_id_use_case: GetExamAssignmentByIdUseCase,
            get_all_exam_variants_use_case: GetAllExamVariantsUseCase,
            self_assign_exam_use_case,
            start_exam_use_case: StartExamUseCase,
            get_active_exam_session_use_case: GetActiveExamSessionUseCase,
            get_current_exam_question_use_case: GetCurrentExamQuestionUseCase,
            answer_exam_question_use_case: AnswerExamQuestionUseCase,
            complete_exam_use_case: CompleteExamUseCase,
            get_exam_question_count_use_case: GetExamQuestionCountUseCase,
            get_next_unanswered_question_use_case,
            get_user_settings_use_case: GetUserSettingsUseCase,
            update_learning_mode_use_case: UpdateLearningModeUseCase,
    ):
        self.get_user_by_id_use_case = get_user_by_id_use_case
        self.get_user_exam_assignments_use_case = get_user_exam_assignments_use_case
        self.get_exam_assignment_by_id_use_case = get_exam_assignment_by_id_use_case
        self.get_all_exam_variants_use_case = get_all_exam_variants_use_case
        self.self_assign_exam_use_case = self_assign_exam_use_case
        self.start_exam_use_case = start_exam_use_case
        self.get_active_exam_session_use_case = get_active_exam_session_use_case
        self.get_current_exam_question_use_case = get_current_exam_question_use_case
        self.answer_exam_question_use_case = answer_exam_question_use_case
        self.complete_exam_use_case = complete_exam_use_case
        self.get_exam_question_count_use_case = get_exam_question_count_use_case
        self.get_next_unanswered_question_use_case = get_next_unanswered_question_use_case
        self.get_user_settings_use_case = get_user_settings_use_case
        self.update_learning_mode_use_case = update_learning_mode_use_case
        self.router = Router()

        # Словарь для отслеживания времени начала ответа на вопрос
        self.question_start_times = {}

        logger.info("Registering EmployeeHandler handlers...")
        self._register_handlers()

    def _register_handlers(self):
        self.router.callback_query.register(self.main_menu, F.data == f"{UserRole.EMPLOYEE.value}_main_menu")
        self.router.callback_query.register(self.profile_callback, F.data == f"{UserRole.EMPLOYEE.value}_profile")
        self.router.callback_query.register(self.show_my_exams, F.data == f"{UserRole.EMPLOYEE.value}_my_exams")
        self.router.callback_query.register(self.show_exams_page, F.data.startswith(f"{UserRole.EMPLOYEE.value}_exams_page_"))
        self.router.callback_query.register(self.show_exam_details, F.data.startswith(f"{UserRole.EMPLOYEE.value}_exam_details_"))
        self.router.callback_query.register(self.show_all_exams, F.data == f"{UserRole.EMPLOYEE.value}_all_exams")
        self.router.callback_query.register(self.show_all_exams_page, F.data.startswith(f"{UserRole.EMPLOYEE.value}_all_exams_page_"))
        self.router.callback_query.register(self.show_free_exam_details, F.data.startswith(f"{UserRole.EMPLOYEE.value}_free_exam_details_"))
        self.router.callback_query.register(self.start_free_exam, F.data.startswith(f"{UserRole.EMPLOYEE.value}_start_free_exam_"))
        self.router.callback_query.register(self.start_exam, F.data.startswith(f"{UserRole.EMPLOYEE.value}_start_exam_"))
        self.router.callback_query.register(self.continue_exam, F.data.startswith(f"{UserRole.EMPLOYEE.value}_continue_exam_"))
        self.router.callback_query.register(self.show_exam_question, F.data.startswith(f"{UserRole.EMPLOYEE.value}_exam_question_"))
        self.router.callback_query.register(self.answer_question, F.data.startswith(f"{UserRole.EMPLOYEE.value}_answer_"))
        self.router.callback_query.register(self.skip_question, F.data.startswith(f"{UserRole.EMPLOYEE.value}_skip_question_"))
        self.router.callback_query.register(self.finish_exam, F.data.startswith(f"{UserRole.EMPLOYEE.value}_finish_exam_"))
        self.router.callback_query.register(self.show_settings, F.data == f"{UserRole.EMPLOYEE.value}_settings")
        self.router.callback_query.register(self.toggle_learning_mode, F.data == f"{UserRole.EMPLOYEE.value}_toggle_learning_mode")
        self.router.callback_query.register(self.next_question_after_learning, F.data.startswith(f"{UserRole.EMPLOYEE.value}_next_question_"))
        logger.info("EmployeeHandler handlers registered")

    @staticmethod
    async def main_menu(callback_query: types.CallbackQuery):
        new_text = (
            "🏢 <b>РАБОТНИК КОМПАНИИ</b>\n\n"
            "🎯 Добро пожаловать в личный кабинет!\n\n"
            "📊 Здесь вы можете:\n"
            "   • Просматривать назначенные экзамены\n"
            "   • Проходить тестирование\n"
            "   • Самостоятельно выбирать экзамены\n"
            "   • Настраивать режим обучения\n\n"
            "Выберите нужный раздел ⬇️"
        )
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
                await callback_query.answer("❌ Пользователь не найден", show_alert=True)
                return

            # Вычисляем срок действия аккаунта
            from datetime import datetime, UTC
            now = datetime.now(UTC)
            active_until = user.active_until
            if active_until.tzinfo is None:
                active_until = active_until.replace(tzinfo=UTC)

            days_left = (active_until - now).days
            status_emoji = "✅" if days_left > 30 else "⚠️" if days_left > 7 else "🔴"

            text = (
                "👤 <b>ВАШ ПРОФИЛЬ</b>\n\n"
                f"🏷 <b>Имя:</b> {user.name}\n"
                f"💼 <b>Роль:</b> Работник компании\n"
                f"🆔 <b>Telegram ID:</b> <code>{user.telegram_id}</code>\n\n"
                f"📅 <b>Дата регистрации:</b>\n"
                f"   └ {user.created_at.strftime('%d.%m.%Y в %H:%M')}\n\n"
                f"{status_emoji} <b>Статус аккаунта:</b>\n"
                f"   └ Активен до {user.active_until.strftime('%d.%m.%Y')}\n"
                f"   └ Осталось дней: <b>{days_left}</b>"
            )
            await callback_query.message.edit_text(
                text,
                reply_markup=get_back_to_employee_menu()
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)

    async def show_my_exams(self, callback_query: types.CallbackQuery):
        """Показывает список назначенных экзаменов"""
        try:
            assignments = self.get_user_exam_assignments_use_case(callback_query.from_user.id)

            if not assignments:
                await callback_query.message.edit_text(
                    "📋 <b>МОИ НАЗНАЧЕНИЯ</b>\n\n"
                    "📭 <i>У вас пока нет назначенных экзаменов</i>\n\n"
                    "💡 <b>Что можно сделать:</b>\n"
                    "   • Выбрать экзамен из раздела «Все экзамены»\n"
                    "   • Дождаться назначения от администратора",
                    reply_markup=get_back_to_employee_menu()
                )
                await callback_query.answer()
                return

            # Сортируем по дате назначения (новые первыми)
            assignments_sorted = sorted(assignments, key=lambda a: a.assigned_at, reverse=True)

            # Подсчитываем статусы
            pending = sum(1 for a in assignments_sorted if a.status.value == 'pending')
            in_progress = sum(1 for a in assignments_sorted if a.status.value == 'in_progress')
            completed = sum(1 for a in assignments_sorted if a.status.value == 'completed')

            await callback_query.message.edit_text(
                "📋 <b>МОИ НАЗНАЧЕНИЯ</b>\n\n"
                f"📊 <b>Статистика:</b>\n"
                f"   • Всего: <b>{len(assignments_sorted)}</b>\n"
                f"   • ⏳ Ожидают: <b>{pending}</b>\n"
                f"   • ▶️ В процессе: <b>{in_progress}</b>\n"
                f"   • ✅ Завершено: <b>{completed}</b>\n\n"
                "🔖 <b>Легенда:</b>\n"
                "   ⏳ Ожидает выполнения\n"
                "   ▶️ В процессе\n"
                "   ✅ Завершен\n"
                "   ❌ Просрочен\n\n"
                "Выберите экзамен ⬇️",
                reply_markup=get_employee_exams_list_keyboard(assignments_sorted, page=0)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

    async def show_all_exams(self, callback_query: types.CallbackQuery):
        """Показывает список всех доступных экзаменов"""
        try:
            exams = self.get_all_exam_variants_use_case()

            if not exams:
                await callback_query.message.edit_text(
                    "📚 <b>ВСЕ ЭКЗАМЕНЫ</b>\n\n"
                    "📭 <i>Пока нет доступных экзаменов</i>\n\n"
                    "⏳ Ожидайте добавления новых тестов от администратора",
                    reply_markup=get_back_to_employee_menu()
                )
                await callback_query.answer()
                return

            # Сортируем по имени
            exams_sorted = sorted(exams, key=lambda e: e.name)

            await callback_query.message.edit_text(
                "📚 <b>ВСЕ ЭКЗАМЕНЫ</b>\n\n"
                f"📖 <b>Доступно экзаменов:</b> {len(exams_sorted)}\n\n"
                "💡 <b>Как это работает:</b>\n"
                "   • Выберите интересующий экзамен\n"
                "   • Ознакомьтесь с описанием\n"
                "   • Начните прохождение\n\n"
                "🎯 Выберите экзамен ⬇️",
                reply_markup=get_employee_all_exams_keyboard(exams_sorted, page=0)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

    async def show_all_exams_page(self, callback_query: types.CallbackQuery):
        """Показывает определенную страницу списка всех экзаменов"""
        page = int(callback_query.data.split("_")[-1])

        try:
            exams = self.get_all_exam_variants_use_case()
            exams_sorted = sorted(exams, key=lambda e: e.name)

            await callback_query.message.edit_text(
                f"📚 <b>ВСЕ ЭКЗАМЕНЫ</b>\n\n"
                f"Доступно экзаменов: {len(exams_sorted)}\n\n"
                f"Выберите экзамен для прохождения:",
                reply_markup=get_employee_all_exams_keyboard(exams_sorted, page=page)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

    async def show_free_exam_details(self, callback_query: types.CallbackQuery):
        """Показывает детальную информацию о свободном экзамене"""
        exam_id = int(callback_query.data.split("_")[-1])

        try:
            exams = self.get_all_exam_variants_use_case()
            exam = next((e for e in exams if e.id == exam_id), None)

            if exam is None:
                await callback_query.answer("❌ Экзамен не найден", show_alert=True)
                return

            # Получаем темы
            themes_text = ""
            if hasattr(exam, 'themes') and exam.themes:
                themes_text = "\n<b>Темы:</b>\n"
                for theme in exam.themes[:5]:  # Показываем первые 5 тем
                    themes_text += f"• {theme.name}\n"
                if len(exam.themes) > 5:
                    themes_text += f"• ... и еще {len(exam.themes) - 5}\n"

            await callback_query.message.edit_text(
                f"📝 <b>ДЕТАЛИ ЭКЗАМЕНА</b>\n\n"
                f"<b>Название:</b> {exam.name}\n"
                f"<b>Описание:</b> {exam.description or 'Не указано'}\n"
                f"<b>Количество вопросов:</b> {exam.total_questions}\n"
                f"{themes_text}\n"
                f"Нажмите \"Начать экзамен\", чтобы пройти тестирование.",
                reply_markup=get_employee_free_exam_details_keyboard(exam_id)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

    async def start_free_exam(self, callback_query: types.CallbackQuery):
        """Начать свободный экзамен (создать назначение и начать)"""
        exam_id = int(callback_query.data.split("_")[-1])

        try:
            # Создаем назначение для работника
            assignment = self.self_assign_exam_use_case(exam_id, callback_query.from_user.id)

            # Начинаем экзамен
            session = self.start_exam_use_case(assignment.id, callback_query.from_user.id)

            await callback_query.answer("✅ Экзамен начат!", show_alert=True)

            # Показываем первый вопрос
            await self._show_question(callback_query.message, session.id, 0)

        except Exception as e:
            logger.error(f"Error starting free exam: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)

    async def show_exams_page(self, callback_query: types.CallbackQuery):
        """Показывает определенную страницу списка экзаменов"""
        page = int(callback_query.data.split("_")[-1])

        try:
            assignments = self.get_user_exam_assignments_use_case(callback_query.from_user.id)
            assignments_sorted = sorted(assignments, key=lambda a: a.assigned_at, reverse=True)

            await callback_query.message.edit_text(
                f"📋 <b>МОИ ЭКЗАМЕНЫ</b>\n\n"
                f"Всего назначено: {len(assignments_sorted)}\n\n"
                f"⏳ - Ожидает выполнения\n"
                f"▶️ - В процессе\n"
                f"✅ - Завершен\n"
                f"❌ - Просрочен\n\n"
                f"Выберите экзамен для просмотра деталей:",
                reply_markup=get_employee_exams_list_keyboard(assignments_sorted, page=page)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

    async def show_exam_details(self, callback_query: types.CallbackQuery):
        """Показывает детальную информацию об экзамене"""
        assignment_id = int(callback_query.data.split("_")[-1])

        try:
            assignment = self.get_exam_assignment_by_id_use_case(assignment_id)

            if assignment is None:
                await callback_query.answer("❌ Экзамен не найден", show_alert=True)
                return

            # Проверяем, что это экзамен текущего пользователя
            if assignment.assigned_to_user_id != callback_query.from_user.id:
                await callback_query.answer("❌ У вас нет доступа к этому экзамену", show_alert=True)
                return

            # Получаем информацию об экзамене
            exams = self.get_all_exam_variants_use_case()
            exam = next((e for e in exams if e.id == assignment.exam_variant_id), None)

            if exam is None:
                await callback_query.answer("❌ Информация об экзамене не найдена", show_alert=True)
                return

            # Формируем статус
            status_text = {
                'pending': '⏳ Ожидает выполнения',
                'in_progress': '▶️ В процессе',
                'completed': '✅ Завершен',
                'expired': '❌ Просрочен'
            }.get(assignment.status.value, '❓ Неизвестно')

            # Формируем дедлайн
            from datetime import datetime, UTC, timezone
            now = datetime.now(UTC)

            # Делаем deadline aware, если он naive
            deadline = assignment.deadline
            if deadline.tzinfo is None:
                deadline = deadline.replace(tzinfo=UTC)

            time_left = deadline - now

            if time_left.total_seconds() > 36000 * 24:  # Больше 100 лет (бессрочно)
                deadline_text = "♾️ Бессрочно"
            elif time_left.total_seconds() < 0:
                deadline_text = f"❌ Просрочен ({deadline.strftime('%d.%m.%Y %H:%M')})"
            else:
                days_left = time_left.days
                hours_left = time_left.seconds // 3600
                deadline_text = f"⏰ До {deadline.strftime('%d.%m.%Y %H:%M')}\n"
                deadline_text += f"Осталось: {days_left} дн. {hours_left} ч."

            # Формируем результат
            result_text = ""
            if assignment.completed_at:
                result_text = f"\n\n<b>Завершен:</b> {assignment.completed_at.strftime('%d.%m.%Y %H:%M')}"
                if assignment.score is not None and assignment.max_score is not None:
                    percentage = (assignment.score / assignment.max_score * 100) if assignment.max_score > 0 else 0
                    result_text += f"\n<b>Результат:</b> {assignment.score}/{assignment.max_score} ({percentage:.1f}%)"

            # Определяем, можно ли начать экзамен
            can_start = assignment.status.value == 'pending'
            is_in_progress = assignment.status.value == 'in_progress'

            await callback_query.message.edit_text(
                f"📋 <b>ДЕТАЛИ ЭКЗАМЕНА</b>\n\n"
                f"<b>Экзамен:</b> {exam.name}\n"
                f"<b>Описание:</b> {exam.description or 'Не указано'}\n"
                f"<b>Количество вопросов:</b> {exam.total_questions}\n\n"
                f"<b>Статус:</b> {status_text}\n"
                f"<b>Назначен:</b> {assignment.assigned_at.strftime('%d.%m.%Y %H:%M')}\n"
                f"<b>Срок выполнения:</b>\n{deadline_text}"
                f"{result_text}",
                reply_markup=get_employee_exam_details_keyboard(assignment_id, can_start, is_in_progress)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

    async def start_exam(self, callback_query: types.CallbackQuery):
        """Начать экзамен"""
        assignment_id = int(callback_query.data.split("_")[-1])

        try:
            # Начинаем экзамен
            session = self.start_exam_use_case(assignment_id, callback_query.from_user.id)

            await callback_query.answer("✅ Экзамен начат!", show_alert=True)

            # Показываем первый вопрос
            await self._show_question(callback_query.message, session.id, 0)

        except Exception as e:
            logger.error(f"Error starting exam: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)

    async def continue_exam(self, callback_query: types.CallbackQuery):
        """Продолжить экзамен"""
        assignment_id = int(callback_query.data.split("_")[-1])

        try:
            # Получаем активную сессию
            session = self.get_active_exam_session_use_case(assignment_id)

            if session is None:
                await callback_query.answer("❌ Активная сессия не найдена", show_alert=True)
                return

            # Определяем следующий неотвеченный вопрос
            next_question_number = self.get_next_unanswered_question_use_case(session.id)

            logger.info(f"Continuing exam session {session.id}, showing question {next_question_number}")

            # Показываем вопрос
            await self._show_question(callback_query.message, session.id, next_question_number)
            await callback_query.answer()

        except Exception as e:
            logger.error(f"Error continuing exam: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)

    async def show_exam_question(self, callback_query: types.CallbackQuery):
        """Показать конкретный вопрос"""
        parts = callback_query.data.split("_")
        session_id = int(parts[-2])
        question_number = int(parts[-1])

        try:
            await self._show_question(callback_query.message, session_id, question_number)
            await callback_query.answer()
        except Exception as e:
            logger.error(f"Error showing question: {e}")
            await callback_query.answer("❌ Ошибка при загрузке вопроса", show_alert=True)

    async def answer_question(self, callback_query: types.CallbackQuery):
        """Записать ответ на вопрос"""
        parts = callback_query.data.split("_")
        session_id = int(parts[-3])
        question_number = int(parts[-2])
        answer_id = int(parts[-1])

        try:
            # Получаем информацию о вопросе
            result = self.get_current_exam_question_use_case(session_id, question_number)
            if result is None:
                await callback_query.answer("❌ Вопрос не найден", show_alert=True)
                return

            question, session_question = result

            # Вычисляем время ответа
            key = f"{callback_query.from_user.id}_{session_id}_{question_number}"
            start_time = self.question_start_times.get(key)

            if start_time:
                time_spent = int((datetime.now(UTC) - start_time).total_seconds())
                del self.question_start_times[key]
            else:
                time_spent = 0

            # Записываем ответ
            self.answer_exam_question_use_case(
                session_id,
                question.id,
                answer_id,
                time_spent
            )

            # Проверяем, нужно ли показывать результат ответа (режим заучивания)
            # Получаем сессию через метод get_active_exam_session_use_case, но нам нужен другой метод
            # Используем exam_session_repository напрямую или создаем новый use case
            session = self.get_active_exam_session_use_case._exam_session_repository.get_session_by_id(session_id)
            if session:
                assignment = self.get_exam_assignment_by_id_use_case(session.exam_assignment_id)
                settings = self.get_user_settings_use_case(callback_query.from_user.id)

                # Проверяем: режим заучивания включен И пользователь сам назначил себе экзамен
                is_self_assigned = assignment.assigned_to_user_id == assignment.assigned_by_user_id
                is_learning_mode = settings and settings.learning_mode_enabled

                if is_learning_mode and is_self_assigned:
                    # Показываем результат ответа
                    selected_answer = next((a for a in question.answers if a.id == answer_id), None)
                    is_correct = selected_answer.is_correct if selected_answer else False

                    # Находим правильный ответ
                    correct_answer = next((a for a in question.answers if a.is_correct), None)

                    total_questions = self.get_exam_question_count_use_case(session_id)
                    next_question = question_number + 1
                    progress = f"{next_question}/{total_questions}"

                    if is_correct:
                        result_text = (
                            "✅ <b>ПРАВИЛЬНО!</b>\n\n"
                            f"📊 <b>Прогресс:</b> {progress}\n\n"
                            f"❓ <b>Вопрос:</b>\n"
                            f"   {question.content}\n\n"
                            f"✔️ <b>Ваш ответ:</b>\n"
                            f"   {selected_answer.content}\n\n"
                            "🎯 <b>Отлично!</b> Вы правильно ответили на вопрос."
                        )
                    else:
                        result_text = (
                            "❌ <b>НЕПРАВИЛЬНО</b>\n\n"
                            f"📊 <b>Прогресс:</b> {progress}\n\n"
                            f"❓ <b>Вопрос:</b>\n"
                            f"   {question.content}\n\n"
                            f"❌ <b>Ваш ответ:</b>\n"
                            f"   {selected_answer.content if selected_answer else 'Не выбран'}\n\n"
                            f"✅ <b>Правильный ответ:</b>\n"
                            f"   {correct_answer.content if correct_answer else 'Не найден'}\n\n"
                            "💡 <i>Запомните правильный ответ для следующего раза!</i>"
                        )

                    total_questions = self.get_exam_question_count_use_case(session_id)
                    next_question = question_number + 1

                    if next_question < total_questions:
                        # Есть еще вопросы - показываем кнопку "Следующий вопрос"
                        await callback_query.message.edit_text(
                            result_text,
                            reply_markup=get_learning_mode_next_question_keyboard(session_id, next_question)
                        )
                    else:
                        # Это был последний вопрос
                        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
                        keyboard = [[
                            InlineKeyboardButton(
                                text="✅ Завершить экзамен",
                                callback_data=f"{UserRole.EMPLOYEE.value}_finish_exam_{session_id}"
                            )
                        ]]
                        await callback_query.message.edit_text(
                            result_text + "\n\n✅ <b>Вы ответили на все вопросы!</b>",
                            reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
                        )

                    await callback_query.answer()
                    return

            # Обычный режим - сразу переходим к следующему вопросу
            await callback_query.answer("✅ Ответ записан")

            # Переходим к следующему вопросу
            total_questions = self.get_exam_question_count_use_case(session_id)
            next_question = question_number + 1

            if next_question < total_questions:
                await self._show_question(callback_query.message, session_id, next_question)
            else:
                # Это был последний вопрос - показываем кнопку завершения
                from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
                keyboard = [[
                    InlineKeyboardButton(
                        text="✅ Завершить экзамен",
                        callback_data=f"{UserRole.EMPLOYEE.value}_finish_exam_{session_id}"
                    )
                ]]
                await callback_query.message.edit_text(
                    "✅ <b>Вы ответили на все вопросы!</b>\n\n"
                    "Нажмите кнопку ниже, чтобы завершить экзамен и узнать результат.",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
                )

        except Exception as e:
            logger.error(f"Error answering question: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.answer(f"❌ {error_message}", show_alert=True)

    async def skip_question(self, callback_query: types.CallbackQuery):
        """Пропустить вопрос"""
        parts = callback_query.data.split("_")
        session_id = int(parts[-2])
        question_number = int(parts[-1])

        try:
            # Сбрасываем таймер
            key = f"{callback_query.from_user.id}_{session_id}_{question_number}"
            if key in self.question_start_times:
                del self.question_start_times[key]

            # Переходим к следующему вопросу
            total_questions = self.get_exam_question_count_use_case(session_id)
            next_question = question_number + 1

            if next_question < total_questions:
                await self._show_question(callback_query.message, session_id, next_question)
                await callback_query.answer("➡️ Вопрос пропущен")
            else:
                await callback_query.answer("Это последний вопрос", show_alert=True)

        except Exception as e:
            logger.error(f"Error skipping question: {e}")
            await callback_query.answer("❌ Ошибка", show_alert=True)

    async def finish_exam(self, callback_query: types.CallbackQuery):
        """Завершить экзамен"""
        session_id = int(callback_query.data.split("_")[-1])

        try:
            # Завершаем экзамен
            session = self.complete_exam_use_case(session_id)

            # Формируем результат
            percentage = 0
            if session.max_possible_score and session.max_possible_score > 0:
                percentage = (session.total_score / session.max_possible_score * 100)

            # Выбираем эмодзи и оценку
            if percentage >= 90:
                result_emoji = "🏆"
                grade = "ОТЛИЧНО"
                grade_emoji = "⭐⭐⭐⭐⭐"
                comment = "Превосходный результат!"
            elif percentage >= 80:
                result_emoji = "🎉"
                grade = "ОТЛИЧНО"
                grade_emoji = "⭐⭐⭐⭐"
                comment = "Отличная работа!"
            elif percentage >= 70:
                result_emoji = "✅"
                grade = "ХОРОШО"
                grade_emoji = "⭐⭐⭐"
                comment = "Хороший результат!"
            elif percentage >= 60:
                result_emoji = "📊"
                grade = "УДОВЛЕТВОРИТЕЛЬНО"
                grade_emoji = "⭐⭐"
                comment = "Есть к чему стремиться"
            else:
                result_emoji = "📉"
                grade = "НЕУДОВЛЕТВОРИТЕЛЬНО"
                grade_emoji = "⭐"
                comment = "Рекомендуем повторить материал"

            await callback_query.message.edit_text(
                f"{result_emoji} <b>ЭКЗАМЕН ЗАВЕРШЕН!</b>\n\n"
                f"🎯 <b>Оценка:</b> {grade}\n"
                f"   {grade_emoji}\n\n"
                f"📊 <b>Результаты:</b>\n"
                f"   • Правильных ответов: <b>{session.total_score:.0f}/{session.max_possible_score:.0f}</b>\n"
                f"   • Процент выполнения: <b>{percentage:.1f}%</b>\n\n"
                f"💬 <i>{comment}</i>\n\n"
                f"🕐 <b>Завершено:</b>\n"
                f"   {session.completed_at.strftime('%d.%m.%Y в %H:%M')}",
                reply_markup=get_exam_completion_keyboard(session.exam_assignment_id, UserRole.EMPLOYEE)
            )
            await callback_query.answer("✅ Экзамен завершен!")

        except Exception as e:
            logger.error(f"Error finishing exam: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)

    async def _show_question(self, message: types.Message, session_id: int, question_number: int):
        """Вспомогательный метод для показа вопроса"""
        result = self.get_current_exam_question_use_case(session_id, question_number)

        if result is None:
            await message.edit_text(
                "❌ <b>ОШИБКА</b>\n\n"
                "❌ Вопрос не найден\n\n"
                "Пожалуйста, вернитесь в меню и попробуйте снова.",
                reply_markup=get_employee_main_menu()
            )
            return

        question, session_question = result
        total_questions = self.get_exam_question_count_use_case(session_id)

        # Перемешиваем ответы
        shuffled_answers = question.answers.copy() if question.answers else []
        random.shuffle(shuffled_answers)

        # Формируем текст с вариантами ответов с красивым форматированием
        answers_text = ""
        answer_emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        for idx, answer in enumerate(shuffled_answers):
            emoji = answer_emojis[idx] if idx < len(answer_emojis) else f"{idx + 1}."
            answers_text += f"\n{emoji} {answer.content}"

        # Прогресс бар
        progress = question_number + 1
        progress_percent = int((progress / total_questions) * 100)
        progress_bars = int(progress_percent / 10)
        progress_bar = "▓" * progress_bars + "░" * (10 - progress_bars)

        # Сохраняем время начала ответа на вопрос
        key = f"{message.chat.id}_{session_id}_{question_number}"
        self.question_start_times[key] = datetime.now(UTC)

        await message.edit_text(
            "📝 <b>ВОПРОС</b>\n\n"
            f"📊 <b>Прогресс:</b> {progress}/{total_questions}\n"
            f"[{progress_bar}] {progress_percent}%\n\n"
            f"❓ <b>Вопрос:</b>\n"
            f"{question.content}\n\n"
            f"📋 <b>Варианты ответа:</b>"
            f"{answers_text}\n\n"
            "💡 Выберите правильный ответ ⬇️",
            reply_markup=get_exam_question_keyboard(
                session_id,
                question_number,
                total_questions,
                shuffled_answers,
                UserRole.EMPLOYEE
            )
        )

    async def show_settings(self, callback_query: types.CallbackQuery):
        """Показать меню настроек работника"""
        try:
            settings = self.get_user_settings_use_case(callback_query.from_user.id)

            mode_status = "🟢 Включен" if settings.learning_mode_enabled else "🔴 Выключен"
            mode_emoji = "✅" if settings.learning_mode_enabled else "❌"

            await callback_query.message.edit_text(
                "⚙️ <b>НАСТРОЙКИ</b>"
                f"{mode_emoji} <b>Режим заучивания</b>\n"
                f"   └ Статус: {mode_status}\n\n"
                "📖 <b>Описание режима:</b>\n"
                "   При включении этого режима вы\n"
                "   будете видеть правильный ответ\n"
                "   после каждого вопроса.\n\n"
                "💡 <b>Для кого подходит:</b>\n"
                "   • Для самостоятельного обучения\n"
                "   • Для закрепления материала\n"
                "   • Для подготовки к экзамену\n\n"
                "⚠️ <i>Работает только для экзаменов,\n"
                "   которые вы назначили себе сами</i>\n\n"
                ""
                "Нажмите кнопку для изменения ⬇️",
                reply_markup=get_employee_settings_keyboard(settings.learning_mode_enabled)
            )
            await callback_query.answer()
        except Exception as e:
            logger.error(f"Error showing settings: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer("❌ Ошибка!", show_alert=True)

    async def toggle_learning_mode(self, callback_query: types.CallbackQuery):
        """Переключить режим заучивания"""
        try:
            # Получаем текущие настройки
            settings = self.get_user_settings_use_case(callback_query.from_user.id)

            # Переключаем режим
            new_mode = not settings.learning_mode_enabled
            self.update_learning_mode_use_case(callback_query.from_user.id, new_mode)

            mode_status = "🟢 Включен" if new_mode else "🔴 Выключен"
            mode_emoji = "✅" if new_mode else "❌"

            # Обновляем сообщение
            await callback_query.message.edit_text(
            "<b>НАСТРОЙКИ</b>"
                ""
                f"{mode_emoji} <b>Режим заучивания</b>\n"
                f"   └ Статус: {mode_status}\n\n"
                "📖 <b>Описание режима:</b>\n"
                "   При включении этого режима вы\n"
                "   будете видеть правильный ответ\n"
                "   после каждого вопроса.\n\n"
                "💡 <b>Для кого подходит:</b>\n"
                "   • Для самостоятельного обучения\n"
                "   • Для закрепления материала\n"
                "   • Для подготовки к экзамену\n\n"
                "⚠️ <i>Работает только для экзаменов,\n"
                "   которые вы назначили себе сами</i>\n\n"
                ""
                "Нажмите кнопку для изменения ⬇️",
                reply_markup=get_employee_settings_keyboard(new_mode)
            )

            status_text = "включен 🟢" if new_mode else "выключен 🔴"
            await callback_query.answer(f"Режим заучивания {status_text}", show_alert=False)
        except Exception as e:
            logger.error(f"Error toggling learning mode: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.answer(f"❌ {error_message}", show_alert=True)

    async def next_question_after_learning(self, callback_query: types.CallbackQuery):
        """Переход к следующему вопросу после показа результата в режиме заучивания"""
        parts = callback_query.data.split("_")
        session_id = int(parts[-2])
        question_number = int(parts[-1])

        try:
            await self._show_question(callback_query.message, session_id, question_number)
            await callback_query.answer()
        except Exception as e:
            logger.error(f"Error showing next question: {e}")
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.answer(f"❌ {error_message}", show_alert=True)


