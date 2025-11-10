from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.domain.entity.user import UserRole
from src.presentation.handler.keyboard.candidate_keyboard import (
    get_exam_question_keyboard,
    get_exam_completion_keyboard
)


def get_employee_main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="📋 Мои назначения",
                callback_data=f"{UserRole.EMPLOYEE.value}_my_exams"
            )
        ],
        [
            InlineKeyboardButton(
                text="📚 Все экзамены",
                callback_data=f"{UserRole.EMPLOYEE.value}_all_exams"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Профиль",
                callback_data=f"{UserRole.EMPLOYEE.value}_profile"
            )
        ],
        [
            InlineKeyboardButton(
                text="⚙️ Настройки",
                callback_data=f"{UserRole.EMPLOYEE.value}_settings"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_back_to_employee_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад в меню",
                callback_data=f"{UserRole.EMPLOYEE.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_employee_exams_list_keyboard(assignments: list, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком назначенных экзаменов для работника"""
    keyboard = []

    # Вычисляем диапазон для текущей страницы
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_assignments = assignments[start_idx:end_idx]

    for assignment in page_assignments:
        # Определяем статус экзамена
        status_emoji = {
            'pending': '⏳',
            'in_progress': '▶️',
            'completed': '✅',
            'expired': '❌'
        }.get(assignment.status.value, '❓')

        keyboard.append([
            InlineKeyboardButton(
                text=f"{status_emoji} Экзамен #{assignment.id}",
                callback_data=f"{UserRole.EMPLOYEE.value}_exam_details_{assignment.id}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.EMPLOYEE.value}_exams_page_{page - 1}"
            )
        )
    if end_idx < len(assignments):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.EMPLOYEE.value}_exams_page_{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад в меню",
            callback_data=f"{UserRole.EMPLOYEE.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_employee_exam_details_keyboard(assignment_id: int, can_start: bool = False, is_in_progress: bool = False) -> InlineKeyboardMarkup:
    """Создает клавиатуру для детальной информации об экзамене"""
    keyboard = []

    if can_start:
        keyboard.append([
            InlineKeyboardButton(
                text="▶️ Начать экзамен",
                callback_data=f"{UserRole.EMPLOYEE.value}_start_exam_{assignment_id}"
            )
        ])
    elif is_in_progress:
        keyboard.append([
            InlineKeyboardButton(
                text="▶️ Продолжить экзамен",
                callback_data=f"{UserRole.EMPLOYEE.value}_continue_exam_{assignment_id}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад к списку",
            callback_data=f"{UserRole.EMPLOYEE.value}_my_exams"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_employee_notification_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для уведомления с кнопкой перехода в меню"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="📋 Перейти в меню",
                callback_data=f"{UserRole.EMPLOYEE.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_employee_all_exams_keyboard(exams: list, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком всех доступных экзаменов для работника"""
    keyboard = []

    # Вычисляем диапазон для текущей страницы
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_exams = exams[start_idx:end_idx]

    for exam in page_exams:
        keyboard.append([
            InlineKeyboardButton(
                text=f"📝 {exam.name}",
                callback_data=f"{UserRole.EMPLOYEE.value}_free_exam_details_{exam.id}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.EMPLOYEE.value}_all_exams_page_{page - 1}"
            )
        )
    if end_idx < len(exams):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.EMPLOYEE.value}_all_exams_page_{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад в меню",
            callback_data=f"{UserRole.EMPLOYEE.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_employee_free_exam_details_keyboard(exam_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для детальной информации о свободном экзамене"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="▶️ Начать экзамен",
                callback_data=f"{UserRole.EMPLOYEE.value}_start_free_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад к списку",
                callback_data=f"{UserRole.EMPLOYEE.value}_all_exams"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_employee_settings_keyboard(learning_mode_enabled: bool) -> InlineKeyboardMarkup:
    """Создает клавиатуру настроек работника"""
    learning_mode_text = "✅ Режим заучивания (вкл.)" if learning_mode_enabled else "❌ Режим заучивания (выкл.)"
    learning_mode_callback = f"{UserRole.EMPLOYEE.value}_toggle_learning_mode"

    keyboard = [
        [
            InlineKeyboardButton(
                text=learning_mode_text,
                callback_data=learning_mode_callback
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад в меню",
                callback_data=f"{UserRole.EMPLOYEE.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_learning_mode_next_question_keyboard(session_id: int, question_number: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для перехода к следующему вопросу в режиме заучивания"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="➡️ Следующий вопрос",
                callback_data=f"{UserRole.EMPLOYEE.value}_next_question_{session_id}_{question_number}"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


