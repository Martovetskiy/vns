import traceback
import hashlib
import logging
from datetime import datetime
from src.domain.entity.user import UserRole

logger = logging.getLogger(__name__)


class ErrorHandler:
    @staticmethod
    def generate_error_code(exception: Exception) -> str:
        error_string = f"{type(exception).__name__}_{str(exception)}_{datetime.now().isoformat()}"
        return hashlib.md5(error_string.encode()).hexdigest()[:8].upper()

    @staticmethod
    def format_error_for_user(exception: Exception, user_role: UserRole) -> str:
        error_code = ErrorHandler.generate_error_code(exception)

        # Логируем ошибку в любом случае
        logger.error(
            f"Error Code: {error_code} | User Role: {user_role.value} | "
            f"Exception: {type(exception).__name__}: {str(exception)}",
            exc_info=True
        )

        if user_role == UserRole.ADMIN:
            # Администратор видит полную информацию об ошибке
            error_details = f"{type(exception).__name__}: {str(exception)}"
            error_trace = traceback.format_exc()

            return (
                f"❌ <b>ПРОИЗОШЛА ОШИБКА</b>\n\n"
                f"🔴 <b>Код ошибки:</b> <code>{error_code}</code>\n\n"
                f"📋 <b>Тип ошибки:</b> <code>{type(exception).__name__}</code>\n\n"
                f"💬 <b>Сообщение:</b>\n<code>{str(exception)}</code>\n\n"
                f"🔍 <b>Полная трассировка:</b>\n<pre>{error_trace}</pre>"
            )
        else:
            # Кандидаты и работники видят только код ошибки
            return (
                f"❌ <b>Произошла ошибка</b>\n\n"
                f"К сожалению, произошла техническая ошибка.\n"
                f"Пожалуйста, попробуйте позже.\n\n"
                f"🔴 <b>Код ошибки:</b> <code>{error_code}</code>\n\n"
                f"💡 Если ошибка повторяется, сообщите администратору этот код."
            )

    @staticmethod
    def format_simple_error(message: str, user_role: UserRole = None) -> str:
        if user_role == UserRole.ADMIN:
            return f"❌ <b>Ошибка</b>\n\n{message}"
        else:
            return f"❌ {message}"

