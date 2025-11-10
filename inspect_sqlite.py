"""
Утилита для просмотра структуры SQLite базы данных
Помогает определить правильные названия таблиц и полей

Использование:
    python inspect_sqlite.py <путь_к_sqlite.db>
"""

import sys
import sqlite3
from pathlib import Path


def inspect_sqlite(sqlite_path: str):
    """Показывает структуру SQLite базы данных"""

    if not Path(sqlite_path).exists():
        print(f"❌ Файл {sqlite_path} не найден!")
        return

    print("="*70)
    print(f"🔍 СТРУКТУРА SQLITE БАЗЫ ДАННЫХ")
    print("="*70)
    print(f"📂 Файл: {sqlite_path}\n")

    conn = sqlite3.connect(sqlite_path)
    cursor = conn.cursor()

    try:
        # Получаем список всех таблиц
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()

        if not tables:
            print("⚠️  Таблицы не найдены в базе данных")
            return

        print(f"📊 Найдено таблиц: {len(tables)}\n")

        for (table_name,) in tables:
            print(f"\n{'─'*70}")
            print(f"📋 Таблица: {table_name}")
            print(f"{'─'*70}")

            # Получаем структуру таблицы
            cursor.execute(f"PRAGMA table_info('{table_name}')")
            columns = cursor.fetchall()

            print(f"\n  Поля:")
            for col in columns:
                col_id, col_name, col_type, not_null, default_val, is_pk = col
                pk_mark = " 🔑 PRIMARY KEY" if is_pk else ""
                null_mark = " NOT NULL" if not_null else ""
                print(f"    • {col_name} ({col_type}){pk_mark}{null_mark}")

            # Получаем количество записей
            cursor.execute(f"SELECT COUNT(*) FROM '{table_name}'")
            count = cursor.fetchone()[0]
            print(f"\n  📦 Записей: {count}")

            # Показываем примеры данных (первые 3 записи)
            if count > 0:
                cursor.execute(f"SELECT * FROM '{table_name}' LIMIT 3")
                rows = cursor.fetchall()

                print(f"\n  Примеры данных (первые {min(3, count)} записей):")
                col_names = [col[1] for col in columns]

                for i, row in enumerate(rows, 1):
                    print(f"\n    Запись {i}:")
                    for col_name, value in zip(col_names, row):
                        # Обрезаем длинные значения
                        str_val = str(value)
                        if len(str_val) > 60:
                            str_val = str_val[:60] + "..."
                        print(f"      {col_name}: {str_val}")

        print(f"\n{'='*70}")
        print("✅ Инспекция завершена")
        print("="*70)

    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

    finally:
        conn.close()


def main():
    if len(sys.argv) < 2:
        print("❌ Укажите путь к SQLite базе данных!")
        print("\nИспользование:")
        print(f"    python {sys.argv[0]} <путь_к_sqlite.db>")
        print("\nПример:")
        print(f"    python {sys.argv[0]} knowledge.db")
        sys.exit(1)

    sqlite_path = sys.argv[1]
    inspect_sqlite(sqlite_path)


if __name__ == "__main__":
    main()

