from aiogram import Router, types, F
import logging

from src.application.usecase.get_exam_assignment_by_id_use_case import GetExamAssignmentByIdUseCase
from src.application.usecase.get_user_exam_assignments_use_case import GetUserExamAssignmentsUseCase
from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.application.usecase.get_all_exam_variants_use_case import GetAllExamVariantsUseCase
from src.domain.entity.user import UserRole
from src.presentation.handler.keyboard.employee_keyboard import (
    get_employee_main_menu,
    get_back_to_employee_menu,
    get_employee_exams_list_keyboard,
    get_employee_exam_details_keyboard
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
    ):
        self.get_user_by_id_use_case = get_user_by_id_use_case
        self.get_user_exam_assignments_use_case = get_user_exam_assignments_use_case
        self.get_exam_assignment_by_id_use_case = get_exam_assignment_by_id_use_case
        self.get_all_exam_variants_use_case = get_all_exam_variants_use_case
        self.router = Router()

        logger.info("Registering EmployeeHandler handlers...")
        self._register_handlers()

    def _register_handlers(self):
        self.router.callback_query.register(self.main_menu, F.data == f"{UserRole.EMPLOYEE.value}_main_menu")
        self.router.callback_query.register(self.profile_callback, F.data == f"{UserRole.EMPLOYEE.value}_profile")
        self.router.callback_query.register(self.show_my_exams, F.data == f"{UserRole.EMPLOYEE.value}_my_exams")
        self.router.callback_query.register(self.show_exams_page, F.data.startswith(f"{UserRole.EMPLOYEE.value}_exams_page_"))
        self.router.callback_query.register(self.show_exam_details, F.data.startswith(f"{UserRole.EMPLOYEE.value}_exam_details_"))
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

    async def show_my_exams(self, callback_query: types.CallbackQuery):
        """Показывает список назначенных экзаменов"""
        try:
            assignments = self.get_user_exam_assignments_use_case(callback_query.from_user.id)

            if not assignments:
                await callback_query.message.edit_text(
                    "📋 <b>МОИ ЭКЗАМЕНЫ</b>\n\n"
                    "У вас пока нет назначенных экзаменов.\n"
                    "Ожидайте назначения от администратора.",
                    reply_markup=get_back_to_employee_menu()
                )
                await callback_query.answer()
                return

            # Сортируем по дате назначения (новые первыми)
            assignments_sorted = sorted(assignments, key=lambda a: a.assigned_at, reverse=True)

            await callback_query.message.edit_text(
                f"📋 <b>МОИ ЭКЗАМЕНЫ</b>\n\n"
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

            await callback_query.message.edit_text(
                f"📋 <b>ДЕТАЛИ ЭКЗАМЕНА</b>\n\n"
                f"<b>Экзамен:</b> {exam.name}\n"
                f"<b>Описание:</b> {exam.description or 'Не указано'}\n"
                f"<b>Количество вопросов:</b> {exam.total_questions}\n\n"
                f"<b>Статус:</b> {status_text}\n"
                f"<b>Назначен:</b> {assignment.assigned_at.strftime('%d.%m.%Y %H:%M')}\n"
                f"<b>Срок выполнения:</b>\n{deadline_text}"
                f"{result_text}",
                reply_markup=get_employee_exam_details_keyboard(assignment_id)
            )
            await callback_query.answer()
        except Exception as e:
            error_message = ErrorHandler.format_error_for_user(e, UserRole.EMPLOYEE)
            await callback_query.message.edit_text(
                error_message,
                reply_markup=get_employee_main_menu()
            )
            await callback_query.answer()

