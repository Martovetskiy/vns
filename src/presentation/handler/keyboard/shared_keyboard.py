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


def get_registration_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с кнопкой для перехода к регистрации"""
    keyboard = [
        [
            InlineKeyboardButton(
                text="📝 Зарегистрироваться",
                callback_data="start_registration"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
