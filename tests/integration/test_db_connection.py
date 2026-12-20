import pytest
from sqlalchemy import create_engine, text

pytestmark = pytest.mark.integration


def test_database_connection(test_database_url):
    engine = create_engine(test_database_url)
    try:
        with engine.connect() as conn:
            assert conn.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        engine.dispose()
