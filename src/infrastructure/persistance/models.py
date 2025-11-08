from datetime import datetime, UTC

from sqlalchemy import Column, Integer, BigInteger, String, Boolean, DateTime, Float

from src.infrastructure.persistance.database import Base


class UserModel(Base):
    __tablename__ = "users"

    telegram_id = Column(BigInteger, primary_key=True, autoincrement=False)
    name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))
    active_until = Column(DateTime, nullable=False)

    def __repr__(self):
        return f"<UserModel(id={self.telegram_id}, name='{self.name}', role='{self.role}')>"


class InviteCodeModel(Base):
    __tablename__ = "invite_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(255), nullable=False, unique=True, index=True)
    user_role = Column(String(50), nullable=False)
    created_by_user_id = Column(BigInteger, nullable=False)
    used_by_user_id = Column(BigInteger, nullable=True)
    is_used = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(UTC))
    used_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<InviteCodeModel(id={self.id}, code='{self.code}', user_role='{self.user_role}', is_used={self.is_used})>"


class ThemeModel(Base):
    __tablename__ = "themes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(String(255), nullable=True)


class QuestionModel(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_theme = Column(Integer, nullable=False)
    content = Column(String, nullable=False)


class AnswerModel(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_question = Column(Integer, nullable=False)
    content = Column(String, nullable=False)
    is_correct = Column(Boolean, nullable=False)


class ExamVariantModel(Base):
    __tablename__ = "exam_variants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(String, nullable=True)
    total_questions = Column(Integer, nullable=False)
    created_by_user_id = Column(BigInteger, nullable=False)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(UTC))


class ExamVariantThemeModel(Base):
    __tablename__ = "exam_variant_themes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    exam_variant_id = Column(Integer, nullable=False)
    theme_id = Column(Integer, nullable=False)


class ExamAssignmentModel(Base):
    __tablename__ = "exam_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    exam_variant_id = Column(Integer, nullable=False)
    assigned_to_user_id = Column(BigInteger, nullable=False)  # Telegram ID кандидата
    assigned_by_user_id = Column(BigInteger, nullable=False)  # Telegram ID администратора
    status = Column(String(50), nullable=False, default='pending')
    assigned_at = Column(DateTime, nullable=False, default=lambda: datetime.now(UTC))
    deadline = Column(DateTime, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    score = Column(Float, nullable=True)
    max_score = Column(Float, nullable=True)

    def __repr__(self):
        return f"<ExamAssignmentModel(id={self.id}, exam_variant_id={self.exam_variant_id}, assigned_to={self.assigned_to_user_id}, status='{self.status}')>"


