from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.domain.entity.user import UserRole


def get_admin_main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="📝 Создать экзамен",
                callback_data=f"{UserRole.ADMIN.value}_create_exam"
            )
        ],
        [
            InlineKeyboardButton(
                text="👔 Создать код для работника",
                callback_data=f"{UserRole.ADMIN.value}_create_{UserRole.EMPLOYEE.value}_code"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Создать код для кандидата",
                callback_data=f"{UserRole.ADMIN.value}_create_{UserRole.CANDIDATE.value}_code"
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_back_to_admin_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад в меню",
                callback_data=f"{UserRole.ADMIN.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_code_created_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="👔 Создать еще код для работника",
                callback_data=f"{UserRole.ADMIN.value}_create_{UserRole.EMPLOYEE.value}_code"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Создать код для кандидата",
                callback_data=f"{UserRole.ADMIN.value}_create_{UserRole.CANDIDATE.value}_code"
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад в меню",
                callback_data=f"{UserRole.ADMIN.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_confirmation_keyboard(action: str, target_id: int) -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="✅ Подтвердить",
                callback_data=f"{UserRole.ADMIN.value}_confirm_{action}_{target_id}"
            ),
            InlineKeyboardButton(
                text="❌ Отмена",
                callback_data=f"{UserRole.ADMIN.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_description_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для шага описания экзамена"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_exam_back_to_name"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Отмена",
                callback_data=f"{UserRole.ADMIN.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_themes_selection_keyboard(themes: list, selected_theme_ids: set[int] = None) -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора тем с чекбоксами"""
    if selected_theme_ids is None:
        selected_theme_ids = set()

    keyboard = []

    for theme in themes:
        is_selected = theme.id in selected_theme_ids
        checkbox = "☑️" if is_selected else "⬜️"
        keyboard.append([
            InlineKeyboardButton(
                text=f"{checkbox} {theme.name}",
                callback_data=f"{UserRole.ADMIN.value}_toggle_theme_{theme.id}"
            )
        ])

    # Кнопка "Далее" активна только если выбрана хотя бы одна тема
    if selected_theme_ids:
        keyboard.append([
            InlineKeyboardButton(
                text="✅ Далее",
                callback_data=f"{UserRole.ADMIN.value}_exam_themes_selected"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="❌ Отмена",
            callback_data=f"{UserRole.ADMIN.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_question_count_keyboard(min_questions: int, max_questions: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора количества вопросов"""
    keyboard = []

    # Предлагаем несколько вариантов
    options = set()
    options.add(min_questions)  # Минимум

    # Добавляем несколько промежуточных значений
    if max_questions > min_questions:
        quarter = min_questions + (max_questions - min_questions) // 4
        half = min_questions + (max_questions - min_questions) // 2
        three_quarters = min_questions + 3 * (max_questions - min_questions) // 4

        if quarter > min_questions:
            options.add(quarter)
        if half > min_questions:
            options.add(half)
        if min_questions < three_quarters < max_questions:
            options.add(three_quarters)

    options.add(max_questions)  # Максимум

    # Сортируем и создаем кнопки
    for count in sorted(options):
        keyboard.append([
            InlineKeyboardButton(
                text=f"{count} вопросов",
                callback_data=f"{UserRole.ADMIN.value}_exam_questions_{count}"
            )
        ])

    # Кнопка для ввода своего значения
    keyboard.append([
        InlineKeyboardButton(
            text="✏️ Ввести свое число",
            callback_data=f"{UserRole.ADMIN.value}_exam_custom_count"
        )
    ])

    keyboard.append([
        InlineKeyboardButton(
            text="❌ Отмена",
            callback_data=f"{UserRole.ADMIN.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_custom_count_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для ввода пользовательского количества вопросов"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_exam_back_to_count"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Отмена",
                callback_data=f"{UserRole.ADMIN.value}_main_menu"
            )
        ]
    ]

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_confirm_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для подтверждения создания экзамена"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="✅ Создать экзамен",
                callback_data=f"{UserRole.ADMIN.value}_exam_confirm_create"
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_exam_back_to_count"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Отмена",
                callback_data=f"{UserRole.ADMIN.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
