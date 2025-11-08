import random
import string

from src.application.service.invite_code_generator import InviteCodeGenerator


class RandomInviteCodeGenerator(InviteCodeGenerator):
    def generate_code(self, length: int = 10) -> str:
        characters = string.ascii_uppercase + string.digits
        return ''.join(random.choice(characters) for _ in range(length))

