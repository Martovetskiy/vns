# Шпаргалка по миграции

## Шаг 1: Проверьте структуру SQLite базы

```bash
python inspect_sqlite.py путь/к/базе.db
```

Должны быть таблицы:
- `темы` с полями `ID_темы`, `Имя_темы`
- `вопросы` с полями `ID_вопроса`, `ID_темы`, `текст_вопроса`
- `ответы` с полями `ID`, `ID_вопроса`, `текст_ответа`, `ответ_правильный`

## Шаг 2: Запустите миграцию

```bash
python migrate_from_sqlite.py путь/к/базе.db ТЕГ
```

Например:
```bash
python migrate_from_sqlite.py lab1.db LAB1
```

## Результат

Все темы получат префикс с тегом:
```
[LAB1] Название темы 1
[LAB1] Название темы 2
[LAB1] Название темы 3
```

## Быстрая проверка после миграции

Запустите Python:
```python
from src.config import DATABASE_URL
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import ThemeModel

database = Database(DATABASE_URL)
with database.get_session() as session:
    themes = session.query(ThemeModel).filter(ThemeModel.name.like('[LAB1]%')).all()
    for theme in themes:
        print(theme.name)
```

