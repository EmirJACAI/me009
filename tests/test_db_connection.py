import os

from sqlalchemy import URL, create_engine, text


def test_database_connection():
    password = os.environ.get("ME009_DB_PASSWORD")
    assert password, "Set the ME009_DB_PASSWORD environment variable first."

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username="postgres",
        password=password,
        host="localhost",
        port=5432,
        database="me009_migration_test",
    )

    engine = create_engine(database_url)
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            assert result.scalar() == 1
    finally:
        engine.dispose()
