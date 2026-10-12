
from pathlib import Path
import getpass
import os
import sys

from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import URL

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.models import Base

config = context.config
target_metadata = Base.metadata


def get_database_url():
    env_url = os.environ.get("ME009_DATABASE_URL")
    if env_url:
        return env_url

    password = getpass.getpass(
        "PostgreSQL password for postgres "
        "(database: me009_migration_test): "
    )
    return URL.create(
        "postgresql+psycopg",
        username="postgres",
        password=password,
        host="localhost",
        port=5432,
        database="me009_migration_test",
    )


def run_migrations_offline():
    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
        compare_type=True,
        version_table_schema="public",
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    engine = create_engine(
        get_database_url(),
        poolclass=pool.NullPool,
    )
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                compare_type=True,
                version_table_schema="public",
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()