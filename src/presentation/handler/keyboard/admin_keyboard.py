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
                text="📋 Назначить экзамен",
                callback_data=f"{UserRole.ADMIN.value}_assign_exam"
            )
        ],
        [
            InlineKeyboardButton(
                text="👥 Управление пользователями",
                callback_data=f"{UserRole.ADMIN.value}_manage_users"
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


def get_themes_selection_keyboard(themes: list, selected_theme_ids: set[int] = None, page: int = 0, page_size: int = 10) -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора тем с чекбоксами и пагинацией"""
    if selected_theme_ids is None:
        selected_theme_ids = set()

    keyboard = []
    
    # Вычисляем общее количество страниц
    total_pages = (len(themes) + page_size - 1) // page_size
    
    # Ограничиваем номер страницы
    page = max(0, min(page, total_pages - 1))
    
    # Получаем темы для текущей страницы
    start_idx = page * page_size
    end_idx = min(start_idx + page_size, len(themes))
    page_themes = themes[start_idx:end_idx]

    # Добавляем темы текущей страницы
    for theme in page_themes:
        is_selected = theme.id in selected_theme_ids
        checkbox = "☑️" if is_selected else "⬜️"
        keyboard.append([
            InlineKeyboardButton(
                text=f"{checkbox} {theme.name}",
                callback_data=f"{UserRole.ADMIN.value}_toggle_theme_{theme.id}"
            )
        ])

    # Добавляем кнопки навигации по страницам (если страниц больше одной)
    if total_pages > 1:
        nav_buttons = []
        
        # Кнопка "Назад"
        if page > 0:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="◀️ Назад",
                    callback_data=f"{UserRole.ADMIN.value}_themes_page_{page - 1}"
                )
            )
        
        # Индикатор страницы
        nav_buttons.append(
            InlineKeyboardButton(
                text=f"· {page + 1}/{total_pages} ·",
                callback_data="noop"
            )
        )
        
        # Кнопка "Вперед"
        if page < total_pages - 1:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="Вперед ▶️",
                    callback_data=f"{UserRole.ADMIN.value}_themes_page_{page + 1}"
                )
            )
        
        keyboard.append(nav_buttons)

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


def get_users_list_keyboard(users: list, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком пользователей с пагинацией"""
    from src.config import SUPER_ADMIN_IDS

    keyboard = []

    # Вычисляем диапазон пользователей для текущей страницы
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_users = users[start_idx:end_idx]

    for user in page_users:
        # Определяем эмодзи для роли
        role_emoji = {
            UserRole.ADMIN.value: "👑",
            UserRole.EMPLOYEE.value: "👔",
            UserRole.CANDIDATE.value: "👤"
        }.get(user.role.value, "❓")

        # Проверяем, является ли пользователь супер-админом
        is_super_admin = user.telegram_id in SUPER_ADMIN_IDS
        super_admin_mark = " 🛡️" if is_super_admin else ""

        keyboard.append([
            InlineKeyboardButton(
                text=f"{role_emoji} {user.name}{super_admin_mark}",
                callback_data=f"{UserRole.ADMIN.value}_select_user_{user.telegram_id}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_users_page_{page - 1}"
            )
        )
    if end_idx < len(users):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.ADMIN.value}_users_page_{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад в меню",
            callback_data=f"{UserRole.ADMIN.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_user_management_keyboard(telegram_id: int, current_role: UserRole) -> InlineKeyboardMarkup:
    """Создает клавиатуру для управления конкретным пользователем"""
    from src.config import SUPER_ADMIN_IDS

    keyboard = []

    # Проверяем, является ли пользователь супер-админом
    is_super_admin = telegram_id in SUPER_ADMIN_IDS

    # Кнопка статистики доступна всем
    keyboard.append([
        InlineKeyboardButton(
            text="📊 Посмотреть статистику",
            callback_data=f"{UserRole.ADMIN.value}_view_stats_{telegram_id}"
        )
    ])

    if not is_super_admin:
        # Кнопки изменения роли
        role_buttons = []

        if current_role != UserRole.ADMIN:
            role_buttons.append([
                InlineKeyboardButton(
                    text="👑 Повысить до Администратора",
                    callback_data=f"{UserRole.ADMIN.value}_change_role_{telegram_id}_{UserRole.ADMIN.value}"
                )
            ])

        if current_role != UserRole.EMPLOYEE:
            role_buttons.append([
                InlineKeyboardButton(
                    text="👔 Изменить на Работника",
                    callback_data=f"{UserRole.ADMIN.value}_change_role_{telegram_id}_{UserRole.EMPLOYEE.value}"
                )
            ])

        if current_role != UserRole.CANDIDATE:
            role_buttons.append([
                InlineKeyboardButton(
                    text="👤 Понизить до Кандидата",
                    callback_data=f"{UserRole.ADMIN.value}_change_role_{telegram_id}_{UserRole.CANDIDATE.value}"
                )
            ])

        keyboard.extend(role_buttons)

        # Кнопка удаления
        keyboard.append([
            InlineKeyboardButton(
                text="🗑️ Удалить пользователя",
                callback_data=f"{UserRole.ADMIN.value}_delete_user_{telegram_id}"
            )
        ])
    else:
        keyboard.append([
            InlineKeyboardButton(
                text="🛡️ Супер-администратор защищен",
                callback_data="noop"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад к списку",
            callback_data=f"{UserRole.ADMIN.value}_manage_users"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_confirm_user_action_keyboard(action: str, telegram_id: int, additional_data: str = "") -> InlineKeyboardMarkup:
    """Создает клавиатуру подтверждения действия с пользователем"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="✅ Подтвердить",
                callback_data=f"{UserRole.ADMIN.value}_confirm_{action}_{telegram_id}_{additional_data}"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Отмена",
                callback_data=f"{UserRole.ADMIN.value}_select_user_{telegram_id}"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_variants_list_keyboard(exam_variants: list, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком вариантов экзаменов"""
    keyboard = []

    # Вычисляем диапазон для текущей страницы
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_exams = exam_variants[start_idx:end_idx]

    for exam in page_exams:
        keyboard.append([
            InlineKeyboardButton(
                text=f"📝 {exam.name} ({exam.total_questions} вопросов)",
                callback_data=f"{UserRole.ADMIN.value}_select_exam_{exam.id}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_exams_page_{page - 1}"
            )
        )
    if end_idx < len(exam_variants):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.ADMIN.value}_exams_page_{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад в меню",
            callback_data=f"{UserRole.ADMIN.value}_main_menu"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_candidates_list_keyboard(candidates: list, exam_id: int, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком кандидатов и работников для назначения экзамена"""
    keyboard = []

    # Вычисляем диапазон для текущей страницы
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_candidates = candidates[start_idx:end_idx]

    for candidate in page_candidates:
        # Определяем иконку в зависимости от роли
        icon = "👤" if candidate.role == UserRole.CANDIDATE else "👔"
        role_text = "Кандидат" if candidate.role == UserRole.CANDIDATE else "Работник"

        keyboard.append([
            InlineKeyboardButton(
                text=f"{icon} {candidate.name} ({role_text})",
                callback_data=f"{UserRole.ADMIN.value}_assign_to_{candidate.telegram_id}_exam_{exam_id}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_candidates_page_{page - 1}_exam_{exam_id}"
            )
        )
    if end_idx < len(candidates):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.ADMIN.value}_candidates_page_{page + 1}_exam_{exam_id}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад к экзаменам",
            callback_data=f"{UserRole.ADMIN.value}_assign_exam"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_exam_assignment_confirm_keyboard(candidate_id: int, exam_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру подтверждения назначения экзамена"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="✅ Назначить экзамен",
                callback_data=f"{UserRole.ADMIN.value}_confirm_assign_{candidate_id}_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_select_exam_{exam_id}"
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


def get_exam_deadline_keyboard(candidate_id: int, exam_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора срока выполнения экзамена"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="⏱️ 1 день",
                callback_data=f"{UserRole.ADMIN.value}_deadline_1_{candidate_id}_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="📅 3 дня",
                callback_data=f"{UserRole.ADMIN.value}_deadline_3_{candidate_id}_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="📆 7 дней",
                callback_data=f"{UserRole.ADMIN.value}_deadline_7_{candidate_id}_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="♾️ Бессрочно",
                callback_data=f"{UserRole.ADMIN.value}_deadline_unlimited_{candidate_id}_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="✏️ Свое число дней",
                callback_data=f"{UserRole.ADMIN.value}_deadline_custom_{candidate_id}_exam_{exam_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_select_exam_{exam_id}"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_back_to_deadline_keyboard(candidate_id: int, exam_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для возврата к выбору срока"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="◀️ Назад к выбору срока",
                callback_data=f"{UserRole.ADMIN.value}_assign_to_{candidate_id}_exam_{exam_id}"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_user_statistics_keyboard(telegram_id: int, assignments_details: list, page: int = 0, items_per_page: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру для просмотра детальной статистики по назначениям с пагинацией"""
    keyboard = []

    # Вычисляем диапазон для текущей страницы
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_assignments = assignments_details[start_idx:end_idx]

    for assignment in page_assignments:
        # Определяем эмодзи статуса
        status_emoji = {
            'pending': '⏳',
            'in_progress': '▶️',
            'completed': '✅',
            'expired': '⏰'
        }.get(assignment['status'], '❓')

        # Формируем текст кнопки
        exam_name = assignment['exam_name'][:30] + '...' if len(assignment['exam_name']) > 30 else assignment['exam_name']

        if assignment['percentage'] is not None:
            button_text = f"{status_emoji} {exam_name} ({assignment['percentage']}%)"
        else:
            button_text = f"{status_emoji} {exam_name}"

        keyboard.append([
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"{UserRole.ADMIN.value}_assignment_details_{assignment['assignment_id']}"
            )
        ])

    # Кнопки навигации
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"{UserRole.ADMIN.value}_stats_page_{telegram_id}_{page - 1}"
            )
        )
    if end_idx < len(assignments_details):
        nav_buttons.append(
            InlineKeyboardButton(
                text="➡️ Далее",
                callback_data=f"{UserRole.ADMIN.value}_stats_page_{telegram_id}_{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад к пользователю",
            callback_data=f"{UserRole.ADMIN.value}_select_user_{telegram_id}"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_assignment_details_keyboard(telegram_id: int, assignment_id: int, page: int = 0, total_pages: int = 1) -> InlineKeyboardMarkup:
    """Создает клавиатуру для детального просмотра назначения с пагинацией"""
    keyboard = []

    # Добавляем навигацию по страницам если есть несколько страниц
    if total_pages > 1:
        nav_buttons = []
        if page > 0:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data=f"{UserRole.ADMIN.value}_assignment_page_{assignment_id}_{telegram_id}_{page - 1}"
                )
            )

        # Показываем текущую страницу
        nav_buttons.append(
            InlineKeyboardButton(
                text=f"• {page + 1}/{total_pages} •",
                callback_data="noop"
            )
        )

        if page < total_pages - 1:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="➡️ Далее",
                    callback_data=f"{UserRole.ADMIN.value}_assignment_page_{assignment_id}_{telegram_id}_{page + 1}"
                )
            )

        keyboard.append(nav_buttons)

    keyboard.append([
        InlineKeyboardButton(
            text="◀️ Назад к статистике",
            callback_data=f"{UserRole.ADMIN.value}_view_stats_{telegram_id}"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)



