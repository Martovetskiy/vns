"""
Скрипт для переноса данных из SQLite базы знаний в PostgreSQL базу проекта.
Позволяет добавить тег к названиям тем в формате [TAG].

Структура SQLite базы:
- main.темы: ID_темы, Имя_темы
- main.вопросы: ID_вопроса, ID_темы, текст_вопроса
- main.ответы: ID, ID_вопроса, текст_ответа, ответ_правильный

Использование:
    python migrate_from_sqlite.py <путь_к_sqlite.db> <тег>

Пример:
    python migrate_from_sqlite.py knowledge.db LAB1
"""

import sys
import sqlite3
from pathlib import Path

from src.config import DATABASE_URL
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import ThemeModel, QuestionModel, AnswerModel


def migrate_from_sqlite(sqlite_path: str, tag: str):
    """
    Переносит данные из SQLite в PostgreSQL с добавлением тега к темам

    Args:
        sqlite_path: Путь к SQLite базе данных
        tag: Тег для добавления к названиям тем (например, LAB1)
    """

    # Проверяем наличие SQLite файла
    if not Path(sqlite_path).exists():
        print(f"❌ Файл {sqlite_path} не найден!")
        return

    # Подключение к SQLite
    print(f"📂 Подключаемся к SQLite: {sqlite_path}")
    sqlite_conn = sqlite3.connect(sqlite_path)
    sqlite_cursor = sqlite_conn.cursor()

    # Подключение к PostgreSQL
    print(f"🐘 Подключаемся к PostgreSQL...")
    database = Database(DATABASE_URL)
    database.create_all()

    try:
        with database.get_session() as pg_session:
            # Читаем темы из SQLite
            print(f"\n📚 Читаем темы из SQLite...")
            sqlite_cursor.execute("SELECT ID_темы, Имя_темы FROM темы")
            sqlite_themes = sqlite_cursor.fetchall()

            if not sqlite_themes:
                print("⚠️  Темы не найдены в SQLite базе!")
                return

            print(f"✅ Найдено тем: {len(sqlite_themes)}")

            # Словарь для маппинга старых ID тем на новые
            theme_id_map = {}

            # Переносим темы
            print(f"\n🔄 Переносим темы с тегом [{tag}]...")
            for sqlite_theme_id, theme_name in sqlite_themes:
                # Добавляем тег к названию темы
                tagged_theme_name = f"[{tag}] {theme_name}"

                # Проверяем, существует ли уже такая тема
                existing_theme = pg_session.query(ThemeModel).filter_by(name=tagged_theme_name).first()

                if existing_theme:
                    print(f"  ⚠️  Тема уже существует: {tagged_theme_name} (ID: {existing_theme.id})")
                    theme_id_map[sqlite_theme_id] = existing_theme.id
                else:
                    # Создаем новую тему
                    new_theme = ThemeModel(
                        name=tagged_theme_name,
                        description=None
                    )
                    pg_session.add(new_theme)
                    pg_session.flush()

                    theme_id_map[sqlite_theme_id] = new_theme.id
                    print(f"  ✅ Создана тема: {tagged_theme_name} (ID: {new_theme.id})")

            pg_session.commit()

            # Читаем вопросы из SQLite
            print(f"\n❓ Читаем вопросы из SQLite...")
            sqlite_cursor.execute("SELECT ID_вопроса, ID_темы, текст_вопроса FROM вопросы")
            sqlite_questions = sqlite_cursor.fetchall()

            print(f"✅ Найдено вопросов: {len(sqlite_questions)}")

            # Словарь для маппинга старых ID вопросов на новые
            question_id_map = {}

            # Переносим вопросы
            print(f"\n🔄 Переносим вопросы...")
            questions_added = 0
            for sqlite_question_id, sqlite_theme_id, question_text in sqlite_questions:
                if sqlite_theme_id not in theme_id_map:
                    print(f"  ⚠️  Пропускаем вопрос ID {sqlite_question_id}: тема ID {sqlite_theme_id} не найдена")
                    continue

                # Создаем новый вопрос
                new_question = QuestionModel(
                    id_theme=theme_id_map[sqlite_theme_id],
                    content=question_text
                )
                pg_session.add(new_question)
                pg_session.flush()

                question_id_map[sqlite_question_id] = new_question.id
                questions_added += 1

                if questions_added % 10 == 0:
                    print(f"  📝 Добавлено вопросов: {questions_added}")

            print(f"  ✅ Всего добавлено вопросов: {questions_added}")
            pg_session.commit()

            # Читаем ответы из SQLite
            print(f"\n💡 Читаем ответы из SQLite...")
            sqlite_cursor.execute("SELECT ID, ID_вопроса, текст_ответа, ответ_правильный FROM ответы")
            sqlite_answers = sqlite_cursor.fetchall()

            print(f"��� Найдено ответов: {len(sqlite_answers)}")

            # Переносим ответы
            print(f"\n🔄 Переносим ответы...")
            answers_added = 0
            for _, sqlite_question_id, answer_text, is_correct in sqlite_answers:
                if sqlite_question_id not in question_id_map:
                    print(f"  ⚠️  Пропускаем ответ: вопрос ID {sqlite_question_id} не найден")
                    continue

                # Создаем новый ответ
                # is_correct в SQLite может быть 0/1 или True/False
                new_answer = AnswerModel(
                    id_question=question_id_map[sqlite_question_id],
                    content=answer_text,
                    is_correct=bool(is_correct)
                )
                pg_session.add(new_answer)
                answers_added += 1

                if answers_added % 50 == 0:
                    print(f"  📝 Добавлено ответов: {answers_added}")

            print(f"  ✅ Всего добавлено ответов: {answers_added}")
            pg_session.commit()

            # Статистика
            print("\n" + "="*70)
            print("✅ Миграция успешно завершена!")
            print("="*70)
            print(f"📚 Тем перенесено: {len(theme_id_map)}")
            print(f"❓ Вопросов перенесено: {len(question_id_map)}")
            print(f"💡 Ответов перенесено: {answers_added}")
            print("="*70)

            # Показываем перенесенные темы
            print(f"\n📋 Перенесенные темы с тегом [{tag}]:")
            for sqlite_theme_id, pg_theme_id in theme_id_map.items():
                theme = pg_session.query(ThemeModel).filter_by(id=pg_theme_id).first()
                q_count = pg_session.query(QuestionModel).filter_by(id_theme=pg_theme_id).count()
                print(f"   • {theme.name} ({q_count} вопросов)")

            print("="*70)

    except Exception as e:
        print(f"\n❌ Ошибка при миграции: {e}")
        import traceback
        traceback.print_exc()

    finally:
        sqlite_conn.close()
        print("\n🔒 SQLite соединение закрыто")


def main():
    """Точка входа в скрипт"""

    if len(sys.argv) < 3:
        print("❌ Недостаточно аргументов!")
        print("\nИспользование:")
        print(f"    python {sys.argv[0]} <путь_к_sqlite.db> <тег>")
        print("\nПример:")
        print(f"    python {sys.argv[0]} knowledge.db LAB1")
        print("\nТег будет добавлен к названию каждой темы в формате [ТЕГ] Название темы")
        sys.exit(1)

    sqlite_path = sys.argv[1]
    tag = sys.argv[2].strip().upper()

    print("="*70)
    print("🔄 МИГРАЦИЯ ДАННЫХ ИЗ SQLite В PostgreSQL")
    print("="*70)
    print(f"📂 SQLite база: {sqlite_path}")
    print(f"🏷️  Тег: [{tag}]")
    print(f"🐘 PostgreSQL: {DATABASE_URL}")
    print("="*70)

    # Подтверждение
    response = input("\n❔ Начать миграцию? (y/n): ").strip().lower()
    if response != 'y':
        print("❌ Миграция отменена")
        sys.exit(0)

    migrate_from_sqlite(sqlite_path, tag)


if __name__ == "__main__":
    main()

