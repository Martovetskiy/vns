"""
Скрипт для заполнения базы данных тестовыми данными по 1 лабораторной работе:
- Темы по СУБД (MSSQL, PostgreSQL)
- 50 вопросов с вариантами ответов
- Один правильный ответ на вопрос
"""

from src.config import DATABASE_URL
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import *


def seed_database():
    """Заполнение базы данных тестовыми данными по лабораторной работе №1"""

    # Инициализация БД
    database = Database(DATABASE_URL)
    database.create_all()

    print("🔄 Начинаем заполнение базы данных тестами по 1 лабораторной работе...")

    with database.get_session() as session:
        # Проверяем, есть ли уже данные
        existing_themes = session.query(ThemeModel).count()
        if existing_themes > 0:
            print(f"⚠️  В базе уже есть {existing_themes} тем. Очистить БД? (y/n)")
            response = input().strip().lower()
            if response == 'y':
                print("🗑️  Удаляем существующие данные...")
                session.query(AnswerModel).delete()
                session.query(QuestionModel).delete()
                session.query(ThemeModel).delete()
                session.commit()
                print("✅ Данные удалены")
            else:
                print("❌ Отмена. Выход.")
                return

        # ============== ДАННЫЕ ДЛЯ ЗАПОЛНЕНИЯ ==============

        themes_data = [
            {
                "name": "Принципы хранения данных MSSQL",
                "description": "Основы хранения данных в Microsoft SQL Server",
                "questions": [
                    {
                        "content": "Какая минимальная единица хранения данных в MSSQL?",
                        "answers": [
                            {"content": "Страница (Page) размером 8 КБ", "is_correct": True},
                            {"content": "Блок размером 4 КБ", "is_correct": False},
                            {"content": "Экстент размером 64 КБ", "is_correct": False},
                            {"content": "Сектор размером 512 байт", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое экстент (Extent) в MSSQL?",
                        "answers": [
                            {"content": "Группа из 8 последовательных страниц (64 КБ)", "is_correct": True},
                            {"content": "Группа из 16 страниц (128 КБ)", "is_correct": False},
                            {"content": "Единица хранения индексов", "is_correct": False},
                            {"content": "Кластер данных", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой тип экстента используется для небольших таблиц в MSSQL?",
                        "answers": [
                            {"content": "Mixed Extent (смешанный экстент)", "is_correct": True},
                            {"content": "Uniform Extent (однородный экстент)", "is_correct": False},
                            {"content": "Dynamic Extent", "is_correct": False},
                            {"content": "Clustered Extent", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Сколько байт в странице MSSQL выделено под данные (без служебной информации)?",
                        "answers": [
                            {"content": "8060 байт", "is_correct": True},
                            {"content": "8192 байта", "is_correct": False},
                            {"content": "8000 байт", "is_correct": False},
                            {"content": "7680 байт", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Принципы хранения данных PostgreSQL",
                "description": "Основы хранения данных в PostgreSQL",
                "questions": [
                    {
                        "content": "Какой размер блока данных по умолчанию в PostgreSQL?",
                        "answers": [
                            {"content": "8 КБ (8192 байта)", "is_correct": True},
                            {"content": "4 КБ (4096 байт)", "is_correct": False},
                            {"content": "16 КБ (16384 байта)", "is_correct": False},
                            {"content": "32 КБ (32768 байта)", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое TOAST в PostgreSQL?",
                        "answers": [
                            {"content": "The Oversized-Attribute Storage Technique - механизм хранения больших значений", "is_correct": True},
                            {"content": "Технология резервного копирования", "is_correct": False},
                            {"content": "Метод индексации данных", "is_correct": False},
                            {"content": "Протокол репликации", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Как PostgreSQL реализует MVCC (Multi-Version Concurrency Control)?",
                        "answers": [
                            {"content": "Через создание версий строк (tuple versions) с использованием XID", "is_correct": True},
                            {"content": "Через блокировки на уровне таблиц", "is_correct": False},
                            {"content": "Через журнал транзакций", "is_correct": False},
                            {"content": "Через snapshot isolation на уровне страниц", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Архитектурные особенности MSSQL",
                "description": "Архитектура Microsoft SQL Server",
                "questions": [
                    {
                        "content": "Какой компонент MSSQL отвечает за управление памятью?",
                        "answers": [
                            {"content": "Buffer Pool (Buffer Manager)", "is_correct": True},
                            {"content": "Query Processor", "is_correct": False},
                            {"content": "Storage Engine", "is_correct": False},
                            {"content": "Resource Governor", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое SQLOS в архитектуре MSSQL?",
                        "answers": [
                            {"content": "SQL Server Operating System - слой абстракции между MSSQL и ОС", "is_correct": True},
                            {"content": "Система безопасности SQL Server", "is_correct": False},
                            {"content": "Язык запросов", "is_correct": False},
                            {"content": "Утилита мониторинга", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой протокол по умолчанию использует MSSQL для сетевого взаимодействия?",
                        "answers": [
                            {"content": "TCP/IP", "is_correct": True},
                            {"content": "Named Pipes", "is_correct": False},
                            {"content": "Shared Memory", "is_correct": False},
                            {"content": "HTTP", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое Lazy Writer в MSSQL?",
                        "answers": [
                            {"content": "Процесс, записывающий \"грязные\" страницы из памяти на диск", "is_correct": True},
                            {"content": "Оптимизатор запросов", "is_correct": False},
                            {"content": "Механизм кэширования", "is_correct": False},
                            {"content": "Планировщик задач", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Архитектурные особенности PostgreSQL",
                "description": "Архитектура PostgreSQL",
                "questions": [
                    {
                        "content": "Какую архитектуру процессов использует PostgreSQL?",
                        "answers": [
                            {"content": "Multi-process архитектуру (отдельный процесс для каждого соединения)", "is_correct": True},
                            {"content": "Multi-threaded архитектуру", "is_correct": False},
                            {"content": "Гибридную архитектуру", "is_correct": False},
                            {"content": "Single-process архитектуру", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое Postmaster в PostgreSQL?",
                        "answers": [
                            {"content": "Главный управляющий процесс PostgreSQL", "is_correct": True},
                            {"content": "Утилита резервного копирования", "is_correct": False},
                            {"content": "Процесс записи WAL", "is_correct": False},
                            {"content": "Планировщик запросов", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой процесс в PostgreSQL отвечает за запись WAL (Write-Ahead Log)?",
                        "answers": [
                            {"content": "WAL Writer", "is_correct": True},
                            {"content": "Postmaster", "is_correct": False},
                            {"content": "Backend Process", "is_correct": False},
                            {"content": "Checkpointer", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Принцип работы RAM-диска",
                "description": "RAM-диск и его использование в СУБД",
                "questions": [
                    {
                        "content": "Что такое RAM-диск?",
                        "answers": [
                            {"content": "Виртуальный диск, использующий оперативную память как хранилище", "is_correct": True},
                            {"content": "Кэш контроллера RAID", "is_correct": False},
                            {"content": "Файл подкачки в оперативной памяти", "is_correct": False},
                            {"content": "Буферный пул СУБД", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какое главное преимущество RAM-диска перед SSD?",
                        "answers": [
                            {"content": "Значительно более высокая скорость доступа (наносекунды vs микросекунды)", "is_correct": True},
                            {"content": "Больший объем хранения", "is_correct": False},
                            {"content": "Сохранение данных при отключении питания", "is_correct": False},
                            {"content": "Меньшая стоимость", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой недостаток RAM-диска критичен для СУБД?",
                        "answers": [
                            {"content": "Потеря данных при отключении питания (энергозависимость)", "is_correct": True},
                            {"content": "Низкая скорость записи", "is_correct": False},
                            {"content": "Ограниченное количество циклов перезаписи", "is_correct": False},
                            {"content": "Высокая латентность", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Для каких данных СУБД целесообразно использовать RAM-диск?",
                        "answers": [
                            {"content": "Для временных данных (TempDB, временные таблицы)", "is_correct": True},
                            {"content": "Для архивных данных", "is_correct": False},
                            {"content": "Для основной базы данных", "is_correct": False},
                            {"content": "Для журналов транзакций", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Назначение и настройка TempDB",
                "description": "TempDB в Microsoft SQL Server",
                "questions": [
                    {
                        "content": "Для чего предназначена TempDB в MSSQL?",
                        "answers": [
                            {"content": "Для хранения временных таблиц, рабочих таблиц и версий строк", "is_correct": True},
                            {"content": "Для резервного копирования", "is_correct": False},
                            {"content": "Для хранения системных метаданных", "is_correct": False},
                            {"content": "Для логирования транзакций", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что происходит с TempDB при перезапуске MSSQL?",
                        "answers": [
                            {"content": "TempDB пересоздается заново (все данные теряются)", "is_correct": True},
                            {"content": "TempDB сохраняет все данные", "is_correct": False},
                            {"content": "TempDB переходит в режим восстановления", "is_correct": False},
                            {"content": "TempDB архивируется", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Сколько файлов TempDB рекомендуется создавать для оптимальной работы?",
                        "answers": [
                            {"content": "От 1 до 8 файлов данных (по числу ядер CPU, но не более 8)", "is_correct": True},
                            {"content": "Всегда 1 файл", "is_correct": False},
                            {"content": "По файлу на каждое ядро процессора без ограничений", "is_correct": False},
                            {"content": "2 файла данных", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какого размера должны быть файлы данных TempDB?",
                        "answers": [
                            {"content": "Все файлы данных должны быть одинакового размера", "is_correct": True},
                            {"content": "Каждый файл должен быть разного размера", "is_correct": False},
                            {"content": "Размер не имеет значения", "is_correct": False},
                            {"content": "Первый файл должен быть самым большим", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Где рекомендуется размещать файлы TempDB?",
                        "answers": [
                            {"content": "На быстром хранилище (SSD) или RAM-диске", "is_correct": True},
                            {"content": "На том же диске, что и системная база данных", "is_correct": False},
                            {"content": "На сетевом хранилище", "is_correct": False},
                            {"content": "На архивном хранилище", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Алгоритм расчета RAM для MSSQL",
                "description": "Настройка памяти для Microsoft SQL Server",
                "questions": [
                    {
                        "content": "Какой параметр определяет максимальный объем памяти для MSSQL?",
                        "answers": [
                            {"content": "max server memory", "is_correct": True},
                            {"content": "buffer pool size", "is_correct": False},
                            {"content": "memory limit", "is_correct": False},
                            {"content": "ram allocation", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Сколько памяти рекомендуется оставлять операционной системе при настройке MSSQL?",
                        "answers": [
                            {"content": "Минимум 4-8 ГБ + дополнительно по 1 ГБ на каждые 8 ГБ RAM свыше 16 ГБ", "is_correct": True},
                            {"content": "1 ГБ независимо от объема RAM", "is_correct": False},
                            {"content": "50% от общей памяти", "is_correct": False},
                            {"content": "2 ГБ для любого сервера", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое Buffer Pool в MSSQL?",
                        "answers": [
                            {"content": "Область памяти для кэширования страниц данных", "is_correct": True},
                            {"content": "Пул соединений", "is_correct": False},
                            {"content": "Очередь запросов", "is_correct": False},
                            {"content": "Временное хранилище для TempDB", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой параметр устанавливает минимальный объем памяти для MSSQL?",
                        "answers": [
                            {"content": "min server memory", "is_correct": True},
                            {"content": "minimum buffer pool", "is_correct": False},
                            {"content": "reserved memory", "is_correct": False},
                            {"content": "base memory allocation", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "pg_dump - резервное копирование PostgreSQL",
                "description": "Утилита pg_dump для создания бэкапов",
                "questions": [
                    {
                        "content": "Что такое pg_dump?",
                        "answers": [
                            {"content": "Утилита для создания логических резервных копий PostgreSQL баз данных", "is_correct": True},
                            {"content": "Процесс очистки данных", "is_correct": False},
                            {"content": "Утилита мониторинга", "is_correct": False},
                            {"content": "Команда оптимизации таблиц", "is_correct": False},
                        ]
                    },
                    {
                        "content": "В каком формате pg_dump может создавать резервные копии?",
                        "answers": [
                            {"content": "Plain text (SQL), custom, directory, tar", "is_correct": True},
                            {"content": "Только SQL формат", "is_correct": False},
                            {"content": "Только бинарный формат", "is_correct": False},
                            {"content": "XML и JSON", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какая утилита используется для восстановления custom-формата pg_dump?",
                        "answers": [
                            {"content": "pg_restore", "is_correct": True},
                            {"content": "pg_load", "is_correct": False},
                            {"content": "psql", "is_correct": False},
                            {"content": "pg_backup", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Блокирует ли pg_dump работу базы данных во время резервного копирования?",
                        "answers": [
                            {"content": "Нет, создает согласованный снимок без блокировки (кроме кратковременных блокировок)", "is_correct": True},
                            {"content": "Да, полностью блокирует БД", "is_correct": False},
                            {"content": "Блокирует только таблицы, которые копирует", "is_correct": False},
                            {"content": "Блокирует запись, но не чтение", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "PostgreSQL процедура VACUUM",
                "description": "Очистка и оптимизация таблиц PostgreSQL",
                "questions": [
                    {
                        "content": "Для чего предназначена процедура VACUUM в PostgreSQL?",
                        "answers": [
                            {"content": "Для очистки \"мертвых\" кортежей (dead tuples) и восстановления места", "is_correct": True},
                            {"content": "Для резервного копирования", "is_correct": False},
                            {"content": "Для индексации таблиц", "is_correct": False},
                            {"content": "Для репликации данных", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое VACUUM FULL?",
                        "answers": [
                            {"content": "Полная перестройка таблицы с возвратом места операционной системе (блокирует таблицу)", "is_correct": True},
                            {"content": "Обычная процедура очистки", "is_correct": False},
                            {"content": "Автоматическая очистка", "is_correct": False},
                            {"content": "Проверка целостности данных", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое autovacuum в PostgreSQL?",
                        "answers": [
                            {"content": "Фоновый процесс, автоматически запускающий VACUUM", "is_correct": True},
                            {"content": "Команда ручной очистки", "is_correct": False},
                            {"content": "Утилита резервного копирования", "is_correct": False},
                            {"content": "Процесс мониторинга", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Почему в PostgreSQL накапливаются \"мертвые\" кортежи?",
                        "answers": [
                            {"content": "Из-за реализации MVCC - старые версии строк остаются до очистки", "is_correct": True},
                            {"content": "Из-за ошибок в данных", "is_correct": False},
                            {"content": "Из-за сбоев сервера", "is_correct": False},
                            {"content": "Из-за неправильных индексов", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "PostgreSQL процедура CHECKPOINT",
                "description": "Контрольные точки в PostgreSQL",
                "questions": [
                    {
                        "content": "Что такое CHECKPOINT в PostgreSQL?",
                        "answers": [
                            {"content": "Точка согласованности, когда все \"грязные\" буферы записываются на диск", "is_correct": True},
                            {"content": "Точка резервного копирования", "is_correct": False},
                            {"content": "Момент запуска вакуума", "is_correct": False},
                            {"content": "Начало транзакции", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой параметр определяет максимальное время между автоматическими checkpoint?",
                        "answers": [
                            {"content": "checkpoint_timeout", "is_correct": True},
                            {"content": "checkpoint_interval", "is_correct": False},
                            {"content": "checkpoint_frequency", "is_correct": False},
                            {"content": "checkpoint_time", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое checkpoint_completion_target?",
                        "answers": [
                            {"content": "Параметр, определяющий долю времени между checkpoint для распределения записи", "is_correct": True},
                            {"content": "Размер checkpoint", "is_correct": False},
                            {"content": "Количество checkpoint в час", "is_correct": False},
                            {"content": "Приоритет checkpoint", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой процесс выполняет checkpoint в PostgreSQL?",
                        "answers": [
                            {"content": "Checkpointer (или Background Writer в старых версиях)", "is_correct": True},
                            {"content": "WAL Writer", "is_correct": False},
                            {"content": "Postmaster", "is_correct": False},
                            {"content": "Backend Process", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Базовые понятия Windows",
                "description": "Основы операционной системы Windows",
                "questions": [
                    {
                        "content": "Что такое NTFS?",
                        "answers": [
                            {"content": "Файловая система Windows New Technology File System", "is_correct": True},
                            {"content": "Протокол сетевой передачи", "is_correct": False},
                            {"content": "Служба безопасности", "is_correct": False},
                            {"content": "Утилита дефрагментации", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое Active Directory?",
                        "answers": [
                            {"content": "Служба каталогов для управления пользователями и ресурсами в сети Windows", "is_correct": True},
                            {"content": "Антивирусная программа", "is_correct": False},
                            {"content": "Файловый менеджер", "is_correct": False},
                            {"content": "Система мониторинга", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой минимальный размер кластера в NTFS по умолчанию?",
                        "answers": [
                            {"content": "4 КБ (4096 байт)", "is_correct": True},
                            {"content": "512 байт", "is_correct": False},
                            {"content": "8 КБ", "is_correct": False},
                            {"content": "64 КБ", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое Windows Service?",
                        "answers": [
                            {"content": "Программа, работающая в фоновом режиме без интерфейса пользователя", "is_correct": True},
                            {"content": "Веб-служба", "is_correct": False},
                            {"content": "Облачное хранилище", "is_correct": False},
                            {"content": "Утилита настройки системы", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой порт по умолчанию использует RDP (Remote Desktop Protocol)?",
                        "answers": [
                            {"content": "3389", "is_correct": True},
                            {"content": "3306", "is_correct": False},
                            {"content": "1433", "is_correct": False},
                            {"content": "5432", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое Windows Registry?",
                        "answers": [
                            {"content": "Иерархическая база данных конфигурационных параметров Windows", "is_correct": True},
                            {"content": "Журнал событий", "is_correct": False},
                            {"content": "Реестр пользователей", "is_correct": False},
                            {"content": "Список установленных программ", "is_correct": False},
                        ]
                    },
                ]
            },
            {
                "name": "Базовые понятия Astra Linux",
                "description": "Основы операционной системы Astra Linux",
                "questions": [
                    {
                        "content": "На базе какого дистрибутива создан Astra Linux?",
                        "answers": [
                            {"content": "Debian", "is_correct": True},
                            {"content": "Red Hat", "is_correct": False},
                            {"content": "Ubuntu", "is_correct": False},
                            {"content": "Fedora", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какая система мандатного контроля используется в Astra Linux?",
                        "answers": [
                            {"content": "Parsec (на основе SELinux)", "is_correct": True},
                            {"content": "AppArmor", "is_correct": False},
                            {"content": "Windows ACL", "is_correct": False},
                            {"content": "RBAC только", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какой менеджер пакетов используется в Astra Linux?",
                        "answers": [
                            {"content": "APT (Advanced Package Tool) и dpkg", "is_correct": True},
                            {"content": "YUM", "is_correct": False},
                            {"content": "RPM", "is_correct": False},
                            {"content": "Pacman", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Что такое \"мандатный контроль доступа\" в Astra Linux?",
                        "answers": [
                            {"content": "Многоуровневая система защиты с метками конфиденциальности", "is_correct": True},
                            {"content": "Двухфакторная аутентификация", "is_correct": False},
                            {"content": "Файрвол", "is_correct": False},
                            {"content": "Система резервного копирования", "is_correct": False},
                        ]
                    },
                    {
                        "content": "Какие уровни защиты поддерживает Astra Linux Special Edition?",
                        "answers": [
                            {"content": "До 1 уровня (самый высокий) по требованиям ФСТЭК России", "is_correct": True},
                            {"content": "Только базовую защиту", "is_correct": False},
                            {"content": "До 3 уровня", "is_correct": False},
                            {"content": "Не имеет сертификации", "is_correct": False},
                        ]
                    },
                ]
            },
        ]

        # ============== ЗАПОЛНЕНИЕ БД ==============

        print("\n📚 Добавляем темы и вопросы по СУБД и ОС...")

        for theme_data in themes_data:
            # Создаем тему
            theme = ThemeModel(
                name=theme_data["name"],
                description=theme_data["description"]
            )
            session.add(theme)
            session.flush()  # Получаем ID темы

            print(f"  ✅ Тема: {theme.name} (ID: {theme.id})")

            # Добавляем вопросы к теме
            for question_data in theme_data["questions"]:
                question = QuestionModel(
                    id_theme=theme.id,
                    content=question_data["content"]
                )
                session.add(question)
                session.flush()  # Получаем ID вопроса

                print(f"    ❓ Вопрос ID: {question.id}")

                # Добавляем ответы к вопросу
                for answer_data in question_data["answers"]:
                    answer = AnswerModel(
                        id_question=question.id,
                        content=answer_data["content"],
                        is_correct=answer_data["is_correct"]
                    )
                    session.add(answer)

                    correct_mark = "✓" if answer.is_correct else " "
                    print(f"      [{correct_mark}] {answer.content[:60]}...")

        # Сохраняем все изменения
        session.commit()

        # Статистика
        themes_count = session.query(ThemeModel).count()
        questions_count = session.query(QuestionModel).count()
        answers_count = session.query(AnswerModel).count()

        print("\n" + "="*70)
        print("✅ База данных успешно заполнена тестами по лабораторной работе №1!")
        print("="*70)
        print(f"📚 Тем: {themes_count}")
        print(f"❓ Вопросов: {questions_count}")
        print(f"💡 Ответов: {answers_count}")
        print("="*70)
        print("\n📋 Темы в базе данных:")

        for theme in session.query(ThemeModel).all():
            q_count = session.query(QuestionModel).filter_by(id_theme=theme.id).count()
            print(f"   • {theme.name} ({q_count} вопросов)")

        print("="*70)


if __name__ == "__main__":
    try:
        seed_database()
    except Exception as e:
        print(f"\n❌ Ошибка при заполнении БД: {e}")
        import traceback
        traceback.print_exc()