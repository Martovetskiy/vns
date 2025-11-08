import datetime

from src.application.service.invite_code_generator import InviteCodeGenerator
from src.domain.entity.invite_code import InviteCode
from src.domain.entity.user import UserRole
from src.domain.repository.invite_code_repository import InviteCodeRepository


class GenerateInviteCodeUseCase:
    def __init__(
            self,
            invite_code_repository: InviteCodeRepository,
            invite_code_generator: InviteCodeGenerator
    ):
        self.invite_code_repository = invite_code_repository
        self.invite_code_generator = invite_code_generator

    def __call__(self, user_role: UserRole, created_user_id: int) -> InviteCode:
        gen_code = self.invite_code_generator.generate_code(length = 10)
        while self.invite_code_repository.find_by_code(gen_code) is not None:
            gen_code = self.invite_code_generator.generate_code(length = 10)

        invite_code = InviteCode(
            code = gen_code,
            user_role = user_role,
            created_by_user_id=created_user_id,
            created_at=datetime.datetime.now()
        )

        result = self.invite_code_repository.add(invite_code)

        return result