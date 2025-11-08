from typing import Generator
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from src.config import DATABASE_URL

Base = declarative_base()

class Database:
    def __init__(self, database_url: str):
        self._engine = create_engine(
            database_url,
            echo=False,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20
        )
        self._session_factory = sessionmaker(
            bind=self._engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False
        )

    def create_all(self):
        Base.metadata.create_all(self._engine)

    def drop_all(self):
        Base.metadata.drop_all(self._engine)

    def get_session(self) -> Session:
        return self._session_factory()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def close(self):
        self._engine.dispose()


_database_instance = None


def get_database() -> Database:
    global _database_instance
    if _database_instance is None:
        if not DATABASE_URL:
            raise ValueError("DATABASE_URL не установлен в переменных окружения")
        _database_instance = Database(DATABASE_URL)
    return _database_instance


def init_database():
    db = get_database()
    db.create_all()

