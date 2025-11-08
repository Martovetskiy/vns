from pydantic import BaseModel


class Answer(BaseModel):
    id_question: int
    content: str
    is_correct: bool
    id: int = -1