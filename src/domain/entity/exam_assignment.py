import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel


class ExamAssignmentStatus(str, Enum):
    PENDING = 'pending'  # Назначен, не начат
    IN_PROGRESS = 'in_progress'  # В процессе выполнения
    COMPLETED = 'completed'  # Завершен
    EXPIRED = 'expired'  # Истек срок


class ExamAssignment(BaseModel):
    id: Optional[int] = None
    exam_variant_id: int
    assigned_to_user_id: int  # Telegram ID кандидата
    assigned_by_user_id: int  # Telegram ID администратора
    status: ExamAssignmentStatus
    assigned_at: datetime.datetime
    deadline: datetime.datetime
    started_at: Optional[datetime.datetime] = None
    completed_at: Optional[datetime.datetime] = None
    score: Optional[float] = None
    max_score: Optional[float] = None

