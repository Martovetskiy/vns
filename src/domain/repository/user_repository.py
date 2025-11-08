from abc import abstractmethod, ABCMeta

from src.domain.entity.user import User
from src.domain.repository.base_repository import BaseRepository


class UserRepository(BaseRepository[int, User], metaclass=ABCMeta):
    @abstractmethod
    def update_name(self, telegram_id: int, name: str) -> User:
        pass

    @abstractmethod
    def update_role(self, telegram_id: int, new_role) -> User:
        pass
