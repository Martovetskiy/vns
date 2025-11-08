from enum import Enum

from pydantic import BaseModel

from src.domain.entity.answer import Answer


class QuestionStatus(Enum):
    UNSEE = "unsee"
    COMPLETED = "completed"
    INCORRECTLY = "incorrectly"


class Question(BaseModel):
    id_theme: int
    content: str
    answers: list[Answer] | None = None
    id: int = -1


class QuestionUserStatus(BaseModel):
    question_id: int
    user_id: int
    exam_id: int
    status: QuestionStatus = QuestionStatus.UNSEE
    user_answer_id: int | None = None
    id: int = -1