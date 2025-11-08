import datetime

from pydantic import BaseModel

from src.domain.entity.user import UserRole


class InviteCode(BaseModel):
    id: int = -1
    code: str
    user_role: UserRole
    created_by_user_id: int
    used_by_user_id: int | None = None
    is_used: bool = False
    created_at: datetime.datetime
    used_at: datetime.datetime | None = None