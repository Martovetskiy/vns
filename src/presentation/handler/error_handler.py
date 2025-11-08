import traceback
import hashlib
from datetime import datetime
from src.domain.entity.user import UserRole


class ErrorHandler:
    @staticmethod
    def generate_error_code(exception: Exception) -> str:
        error_string = f"{type(exception).__name__}_{str(exception)}_{datetime.now().isoformat()}"
        return hashlib.md5(error_string.encode()).hexdigest()[:8].upper()

    @staticmethod
    def format_error_for_user(exception: Exception, user_role: UserRole) -> str:
        error_code = ErrorHandler.generate_error_code(exception)

        if user_role == UserRole.ADMIN:
            error_details = f"{type(exception).__name__}: {str(exception)}"
            error_trace = traceback.format_exc()

            return (
                f"❌ <b>Произошла ошибка</b>\n\n"
                f"🔴 <b>Код ошибки:</b> <code>{error_code}</code>\n\n"
                f"📋 <b>Детали:</b>\n<code>{error_details}</code>\n\n"
                f"🔍 <b>Трассировка:</b>\n<pre>{error_trace[-500:]}</pre>"
            )
        else:
            role_name = "сотрудник" if user_role == UserRole.EMPLOYEE else "пользователь"
            return (
                f"❌ <b>Произошла ошибка</b>\n\n"
                f"К сожалению, произошла техническая ошибка.\n"
                f"Пожалуйста, повторите попытку позже.\n\n"
                f"🔴 <b>Код ошибки:</b> <code>{error_code}</code>\n\n"
                f"💡 Если ошибка повторяется, сообщите администратору код ошибки."
            )

    @staticmethod
    def format_simple_error(message: str, user_role: UserRole = None) -> str:
        if user_role == UserRole.ADMIN:
            return f"❌ <b>Ошибка</b>\n\n{message}"
        else:
            return f"❌ {message}"

