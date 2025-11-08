from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.domain.entity.user import UserRole


def get_candidate_main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                text="Профиль 👤",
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
