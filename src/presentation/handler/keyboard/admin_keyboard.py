from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.domain.entity.user import UserRole


def get_admin_main_menu() -> InlineKeyboardMarkup:
    keyboard = [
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