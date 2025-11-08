from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.domain.entity.user import UserRole


def get_candidate_main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="📋 Мои экзамены",
                callback_data=f"{UserRole.CANDIDATE.value}_my_exams"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Профиль",
                callback_data=f"{UserRole.CANDIDATE.value}_profile"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_back_to_candidate_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад в меню",
                callback_data=f"{UserRole.CANDIDATE.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_candidate_exams_list_keyboard(assignments: list, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком назначенных экзаменов для кандидата"""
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
                callback_data=f"{UserRole.CANDIDATE.value}_exam_details_{assignment.id}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.CANDIDATE.value}_exams_page_{page - 1}"
            )
        )
    if end_idx < len(assignments):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.CANDIDATE.value}_exams_page_{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад в меню",
            callback_data=f"{UserRole.CANDIDATE.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_details_keyboard(assignment_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для детальной информации об экзамене"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад к списку",
                callback_data=f"{UserRole.CANDIDATE.value}_my_exams"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_notification_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для уведомления с кнопкой перехода в меню"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="📋 Перейти в меню",
                callback_data=f"{UserRole.CANDIDATE.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


