from abc import abstractmethod, ABC
from typing import List, Optional
from typing import TypeVar, Generic

ID = TypeVar("ID")
ENTITY = TypeVar("ENTITY")

class BaseRepository(ABC, Generic[ID, ENTITY]):
    @abstractmethod
    def find_all(self) -> List[ENTITY]:
        pass

    @abstractmethod
    def find_by_id(self, id_: ID) -> Optional[ENTITY]:
        pass

    @abstractmethod
    def add(self, entity: ENTITY) -> ENTITY:
        pass

    @abstractmethod
    def update(self, entity: ENTITY) -> ENTITY:
        pass

    @abstractmethod
    def delete_by_id(self, id_: ID):
        pass