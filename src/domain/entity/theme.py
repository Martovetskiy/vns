from pydantic import BaseModel


class Theme(BaseModel):
    name: str
    description: str | None = None
    id: int = -1