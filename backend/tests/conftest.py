"""Pytest configuration and fixtures."""

import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Use file-based SQLite for testing (in-memory doesn't work with TestClient)
# Using a temp file ensures each test run has a clean database
import tempfile
import os

test_db_fd, test_db_path = tempfile.mkstemp(suffix='.db')
os.close(test_db_fd)

TEST_DATABASE_URL = f"sqlite:///{test_db_path}"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def database():
    """Create test database tables for all tests."""
    from app.models import Base
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """Create a test database session."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(db: Session) -> TestClient:
    """Create a test client with database override."""
    from app.database import get_db
    from app.main import app

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


@pytest.fixture
def temp_upload_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for file uploads."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


def cleanup_test_database():
    """Clean up test database file."""
    try:
        os.unlink(test_db_path)
    except FileNotFoundError:
        pass


# Register cleanup
import atexit
atexit.register(cleanup_test_database)
