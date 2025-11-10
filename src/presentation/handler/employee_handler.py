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
                    "У вас пока нет назначенных экзаменов.\n"
                    "Вы можете выбрать экзамен из раздела \"Все экзамены\".",
                    reply_markup=get_back_to_employee_menu()
                )
                await callback_query.answer()
                return

            # Сортируем по дате назначения (новые первыми)
            assignments_sorted = sorted(assignments, key=lambda a: a.assigned_at, reverse=True)

            await callback_query.message.edit_text(
                f"📋 <b>МОИ НАЗНАЧЕНИЯ</b>\n\n"
                f"Всего назначено: {len(assignments_sorted)}\n\n"
                f"⏳ - Ожидает выполнения\n"
                f"▶️ - В процессе\n"
                f"✅ - Завершен\n"
                f"❌ - Просрочен\n\n"
                f"Выберите экзамен для просмотра деталей:",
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
                    "Нет доступных экзаменов.",
                    reply_markup=get_back_to_employee_menu()
                )
                await callback_query.answer()
                return

            # Сортируем по имени
            exams_sorted = sorted(exams, key=lambda e: e.name)

            await callback_query.message.edit_text(
                f"📚 <b>ВСЕ ЭКЗАМЕНЫ</b>\n\n"
                f"Доступно экзаменов: {len(exams_sorted)}\n\n"
                f"Выберите экзамен для прохождения:",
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

                    if is_correct:
                        result_text = (
                            f"✅ <b>Правильно!</b>\n\n"
                            f"<b>Вопрос:</b> {question.content}\n\n"
                            f"<b>Ваш ответ:</b> {selected_answer.content}"
                        )
                    else:
                        result_text = (
                            f"❌ <b>Неправильно</b>\n\n"
                            f"<b>Вопрос:</b> {question.content}\n\n"
                            f"<b>Ваш ответ:</b> {selected_answer.content if selected_answer else 'Не выбран'}\n\n"
                            f"<b>Правильный ответ:</b> {correct_answer.content if correct_answer else 'Не найден'}"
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

            result_emoji = "🎉" if percentage >= 80 else "✅" if percentage >= 60 else "📊"

            await callback_query.message.edit_text(
                f"{result_emoji} <b>ЭКЗАМЕН ЗАВЕРШЕН!</b>\n\n"
                f"<b>Ваш результат:</b>\n"
                f"Правильных ответов: {session.total_score}/{session.max_possible_score}\n"
                f"Процент: {percentage:.1f}%\n\n"
                f"Время завершения: {session.completed_at.strftime('%d.%m.%Y %H:%M')}",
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
                "❌ Вопрос не найден",
                reply_markup=get_employee_main_menu()
            )
            return

        question, session_question = result
        total_questions = self.get_exam_question_count_use_case(session_id)

        # Перемешиваем ответы
        shuffled_answers = question.answers.copy() if question.answers else []
        random.shuffle(shuffled_answers)

        # Формируем текст с вариантами ответов
        answers_text = ""
        for idx, answer in enumerate(shuffled_answers, start=1):
            answers_text += f"\n{idx}. {answer.content}"

        # Сохраняем время начала ответа на вопрос
        key = f"{message.chat.id}_{session_id}_{question_number}"
        self.question_start_times[key] = datetime.now(UTC)

        await message.edit_text(
            f"📝 <b>Вопрос {question_number + 1} из {total_questions}</b>\n\n"
            f"{question.content}\n"
            f"{answers_text}\n\n"
            f"Выберите вариант ответа:",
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

            await callback_query.message.edit_text(
                "⚙️ <b>НАСТРОЙКИ</b>\n\n"
                f"<b>Режим заучивания:</b> {'✅ Включен' if settings.learning_mode_enabled else '❌ Выключен'}\n\n"
                "ℹ️ <i>Режим заучивания</i> - при включении этого режима после каждого ответа "
                "на вопрос вы будете видеть правильный ответ и пояснения. "
                "Это помогает лучше запоминать материал во время прохождения экзамена.\n\n"
                "Нажмите на кнопку, чтобы переключить режим:",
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

            # Обновляем сообщение
            await callback_query.message.edit_text(
                "⚙️ <b>НАСТРОЙКИ</b>\n\n"
                f"<b>Режим заучивания:</b> {'✅ Включен' if new_mode else '❌ Выключен'}\n\n"
                "ℹ️ <i>Режим заучивания</i> - при включении этого режима после каждого ответа "
                "на вопрос вы будете видеть правильный ответ и пояснения. "
                "Это помогает лучше запоминать материал во время прохождения экзамена.\n\n"
                "Нажмите на кнопку, чтобы переключить режим:",
                reply_markup=get_employee_settings_keyboard(new_mode)
            )

            status_text = "включен ✅" if new_mode else "выключен ❌"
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


