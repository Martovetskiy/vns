import datetime
from enum import Enum

from pydantic import BaseModel


class UserRole(str, Enum):
    ADMIN = 'admin'
    EMPLOYEE = 'employee'
    CANDIDATE = 'candidate'

class User(BaseModel):
    telegram_id: int
    name: str
    role: UserRole
    created_at: datetime.datetime
    updated_at: datetime.datetime
    active_until: datetime.datetime