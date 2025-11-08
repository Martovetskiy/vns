from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.domain.entity.user import UserRole


def get_shared_main_menu(user_role: UserRole) -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="Войти в систему",
                callback_data=f"{user_role.value}_main_menu"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)