"""Сущности для отслеживания процесса сдачи экзамена"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from enum import Enum


class ExamSessionStatus(str, Enum):
    """Статус сессии экзамена"""
    ACTIVE = 'active'  # Активна, идет прохождение
    COMPLETED = 'completed'  # Завершена
    ABANDONED = 'abandoned'  # Прервана/брошена


class ExamSession(BaseModel):
    """Сессия прохождения экзамена - основная единица телеметрии"""
    id: Optional[int] = None
    exam_assignment_id: int  # Связь с назначением экзамена
    user_id: int  # Telegram ID сдающего
    status: ExamSessionStatus
    started_at: datetime  # Время начала
    completed_at: Optional[datetime] = None  # Время завершения
    total_score: Optional[float] = None  # Итоговый балл
    max_possible_score: Optional[float] = None  # Максимально возможный балл


class ExamQuestionAnswer(BaseModel):
    """Ответ пользователя на конкретный вопрос в рамках сессии"""
    id: Optional[int] = None
    exam_session_id: int  # К какой сессии относится
    question_id: int  # ID вопроса
    selected_answer_id: Optional[int] = None  # ID выбранного ответа (может быть None если пропущен)
    is_correct: Optional[bool] = None  # Правильность ответа
    answered_at: datetime  # Время ответа
    time_spent_seconds: int  # Сколько секунд потрачено на вопрос


class ExamSessionQuestion(BaseModel):
    """Вопрос в рамках сессии экзамена с перемешанными ответами"""
    id: Optional[int] = None
    exam_session_id: int
    question_id: int  # Оригинальный ID вопроса
    question_order: int  # Порядок вопроса в экзамене (0-based)
    shown_at: datetime  # Когда вопрос был показан пользователю

