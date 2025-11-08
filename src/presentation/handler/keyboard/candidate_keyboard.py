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


def get_exam_details_keyboard(assignment_id: int, can_start: bool = False, is_in_progress: bool = False) -> InlineKeyboardMarkup:
    """Создает клавиатуру для детальной информации об экзамене"""
    keyboard = []

    if can_start:
        keyboard.append([
            InlineKeyboardButton(
                text="▶️ Начать экзамен",
                callback_data=f"{UserRole.CANDIDATE.value}_start_exam_{assignment_id}"
            )
        ])
    elif is_in_progress:
        keyboard.append([
            InlineKeyboardButton(
                text="▶️ Продолжить экзамен",
                callback_data=f"{UserRole.CANDIDATE.value}_continue_exam_{assignment_id}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад к списку",
            callback_data=f"{UserRole.CANDIDATE.value}_my_exams"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_question_keyboard(
        session_id: int,
        question_number: int,
        total_questions: int,
        answers: list,
        role: UserRole = UserRole.CANDIDATE
) -> InlineKeyboardMarkup:
    """Создает клавиатуру для вопроса экзамена с вариантами ответов"""
    keyboard = []

    # Добавляем варианты ответов (кнопки с цифрами 1, 2, 3, 4...)
    for idx, answer in enumerate(answers, start=1):
        keyboard.append([
            InlineKeyboardButton(
                text=f"{idx}",
                callback_data=f"{role.value}_answer_{session_id}_{question_number}_{answer.id}"
            )
        ])

    # Навигация
    nav_buttons = []

    if question_number > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{role.value}_exam_question_{session_id}_{question_number - 1}"
            )
        )

    if question_number < total_questions - 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text="Пропустить ➡️",
                callback_data=f"{role.value}_skip_question_{session_id}_{question_number}"
            )
        )
    else:
        # На последнем вопросе - кнопка завершения
        keyboard.append([
            InlineKeyboardButton(
                text="✅ Завершить экзамен",
                callback_data=f"{role.value}_finish_exam_{session_id}"
            )
        ])

    if nav_buttons:
        keyboard.append(nav_buttons)

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_completion_keyboard(assignment_id: int, role: UserRole = UserRole.CANDIDATE) -> InlineKeyboardMarkup:
    """Клавиатура после завершения экзамена"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад в меню",
                callback_data=f"{role.value}_main_menu"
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


