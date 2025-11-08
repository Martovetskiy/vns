from abc import abstractmethod, ABCMeta
from typing import Optional

from src.domain.entity.invite_code import InviteCode
from src.domain.repository.base_repository import BaseRepository


class InviteCodeRepository(BaseRepository[int, InviteCode], metaclass=ABCMeta):
    @abstractmethod
    def find_by_code(self, code: str) -> Optional[InviteCode]:
        pass