"""Миграция для добавления таблиц сессий экзаменов"""
from src.infrastructure.persistance.database import Database
from src.config import DATABASE_URL

if __name__ == "__main__":
    print("Запуск миграции...")
    database = Database(DATABASE_URL)
    database.create_all()
    print("Миграция завершена успешно!")
    print("Созданы таблицы:")
    print("  - exam_sessions")
    print("  - exam_session_questions")
    print("  - exam_question_answers")

