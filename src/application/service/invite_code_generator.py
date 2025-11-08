from abc import ABC, abstractmethod


class InviteCodeGenerator(ABC):
    @abstractmethod
    def generate_code(self, length: int = 10) -> str:
        pass