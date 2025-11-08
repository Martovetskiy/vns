from datetime import datetime
from typing import Optional

from src.config import SUPER_ADMIN_IDS
from src.domain.entity.user import User, UserRole
from src.domain.repository.invite_code_repository import InviteCodeRepository
from src.domain.repository.user_repository import UserRepository


class RegisterUserUseCase:
    def __init__(self,
                 user_repository: UserRepository,
                 invite_code_repository: InviteCodeRepository,
        ):
        self.user_repository = user_repository
        self.invite_code_repository = invite_code_repository


    def __call__(self, telegram_id: int, name: str, code: Optional[str] = None) -> User:
        if code is None:
            if telegram_id in SUPER_ADMIN_IDS:
                user = User(
                    telegram_id=telegram_id,
                    name=name,
                    role=UserRole.ADMIN,
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    active_until=datetime.now(),
                )
                return self.user_repository.add(user)
            else:
                raise ValueError("Non-admin user must provide an invite code")

        invite = self.invite_code_repository.find_by_code(code)
        if invite is None:
            raise ValueError("Invalid invite code")

        if invite.is_used:
            raise ValueError("Code already used")

        invite.is_used = True

        self.invite_code_repository.update(invite)

        user = User(
            telegram_id=telegram_id,
            name=name,
            role=invite.user_role,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            active_until=datetime.now(),
        )

        created = self.user_repository.add(user)

        return created
