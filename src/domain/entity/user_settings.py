from dataclasses import dataclass
from datetime import datetime


@dataclass
class UserSettings:
    """Настройки пользователя"""
    user_id: int  # Telegram ID
    learning_mode_enabled: bool = False  # Режим заучивания
    created_at: datetime = None
    updated_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            from datetime import datetime, UTC
            self.created_at = datetime.now(UTC)
        if self.updated_at is None:
            self.updated_at = self.created_at

