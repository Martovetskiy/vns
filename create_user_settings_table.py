"""
Скрипт для создания таблицы user_settings
"""
from src.infrastructure.persistance.database import Database
from src.config import DATABASE_URL

if __name__ == "__main__":
    print("Creating user_settings table...")
    database = Database(DATABASE_URL)
    database.create_all()
    print("✅ user_settings table created successfully!")

