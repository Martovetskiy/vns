from typing import List

from src.domain.entity.user import User
from src.domain.repository.user_repository import UserRepository


class GetAllUsersUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def __call__(self) -> List[User]:
        return self.user_repository.find_all()

