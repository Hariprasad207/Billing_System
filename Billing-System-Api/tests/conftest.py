import os

import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

TEST_DATABASE_NAME = "pharmacy_management_test"

settings = get_settings()

if not settings.database_url_test:
    raise pytest.UsageError("DATABASE_URL_TEST must be configured.")

if make_url(settings.database_url_test).database != TEST_DATABASE_NAME:
    raise pytest.UsageError(
        f"DATABASE_URL_TEST must point to '{TEST_DATABASE_NAME}'."
    )

# Override any normal database URL before the engine is created.
os.environ["DATABASE_URL"] = settings.database_url_test
get_settings.cache_clear()

from app.db.session import engine


def pytest_sessionstart(session):
    actual_database = engine.url.database

    if actual_database != TEST_DATABASE_NAME:
        raise pytest.UsageError(
            "Unsafe test database configuration. "
            f"Expected '{TEST_DATABASE_NAME}', "
            f"but connected database is '{actual_database}'."
        )

@pytest.fixture()
def db_session():
    connection = engine.connect()
    outer_transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        outer_transaction.rollback()
        connection.close()