from typing import Generator
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app


SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def get_test_engine() -> Engine:
    """Получить тестовый движок БД."""
    return test_engine


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Создать новую сессию базы данных для каждого теста."""
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Создать тестовый клиент с переопределением сессии БД."""
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    
    with patch("app.main.get_engine", get_test_engine):
        with TestClient(app) as test_client:
            yield test_client
    
    app.dependency_overrides.clear()
