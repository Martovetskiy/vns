from typing import Optional

from src.domain.entity.user import User
from src.domain.repository.user_repository import UserRepository


class GetUserByIdUseCase:
    def __init__(
            self,
            user_repository: UserRepository,
    ):
        self.user_repository = user_repository

    def __call__(self, id_: int) -> Optional[User]:
        return self.user_repository.find_by_id(id_)
