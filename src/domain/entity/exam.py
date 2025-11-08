from datetime import datetime

from pydantic import BaseModel

from src.domain.entity.question import QuestionUserStatus
from src.domain.entity.theme import Theme
from src.domain.entity.user import User


class Exam(BaseModel):
    user_id: int
    start_time: datetime
    end_time: datetime | None = None
    results: list[QuestionUserStatus] | None = None
    id: int = -1

class ExamVariant(BaseModel):
    name: str
    description: str | None = None
    total_questions: int  # Общее количество вопросов в экзамене
    created_by_user_id: int | None = None
    themes: list[Theme] | None = None
    created_by: User | None = None
    id: int = -1

class ExamVariantTheme(BaseModel):
    exam_variant_id: int
    theme_id: int
    id: int = -1
