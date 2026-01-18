from functools import lru_cache
from typing import Generator

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

from app.config import get_settings

Base = declarative_base()


@lru_cache()
def get_engine() -> Engine:
    """Получить закэшированный экземпляр движка БД."""
    settings = get_settings()
    return create_engine(settings.database_url)


def get_session_local() -> sessionmaker:
    """Получить фабрику сессий."""
    return sessionmaker(autocommit=False, autoflush=False, bind=get_engine())


def get_db() -> Generator[Session, None, None]:
    """Зависимость для получения сессии базы данных."""
    SessionLocal = get_session_local()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
