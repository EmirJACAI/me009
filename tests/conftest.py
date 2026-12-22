"""Shared fixtures.

Safety rules for database tests:
* They run only against ME009_TEST_DATABASE_URL, and only if its database
  name ends with ``_test``. The main database is never touched.
* Migration tests create a throw-away database named ``me009_pytest_<id>_test``
  and drop it afterwards.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEST_URL_ENV = "ME009_TEST_DATABASE_URL"


@pytest.fixture(scope="session")
def test_database_url() -> URL:
    raw = os.environ.get(TEST_URL_ENV)
    if not raw:
        pytest.skip(f"{TEST_URL_ENV} is not set; integration tests skipped.")
    url = make_url(raw)
    if not (url.database or "").endswith("_test"):
        pytest.fail(
            f"{TEST_URL_ENV} must point to a database whose name ends with '_test' "
            f"(got '{url.database}'). Refusing to run tests against it."
        )
    return url


@pytest.fixture
def scratch_database_url(test_database_url: URL):
    """A brand-new empty database, dropped after the test."""
    name = f"me009_pytest_{uuid.uuid4().hex[:10]}_test"
    admin = create_engine(test_database_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    try:
        yield test_database_url.set(database=name)
    finally:
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


def make_alembic_config(url: URL | str | None = None) -> Config:
    cfg = Config(str(PROJECT_ROOT / "alembic.ini"))
    if url is not None:
        cfg.attributes["sqlalchemy_url"] = url
    return cfg


@pytest.fixture
def alembic_config():
    return make_alembic_config
