"""Alembic environment for ME009.

Non-interactive: the database URL comes from the application settings
(ME009_DATABASE_URL or ME009_DB_*), never from a prompt.
"""

from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import create_engine, pool

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.db.migration_guard import assert_migration_allowed  # noqa: E402
from app.db.schemas import PROJECT_SCHEMAS  # noqa: E402
from app.models import Base  # noqa: E402

config = context.config
target_metadata = Base.metadata

VERSION_TABLE_SCHEMA = "public"
READ_ONLY_COMMANDS = {"current", "check", "heads", "history", "branches", "show"}

# Only when started from the `alembic` CLI: show progress without disabling
# the loggers of an embedding application (e.g. pytest).
if config.config_file_name is not None and config.cmd_opts is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)


def get_database_url():
    url = config.attributes.get("sqlalchemy_url")
    return url or get_settings().sqlalchemy_url()


def _command_name() -> str | None:
    cmd = getattr(getattr(config, "cmd_opts", None), "cmd", None)
    return cmd[0].__name__ if cmd else None


def include_name(name, type_, parent_names):
    if type_ == "schema":
        return name is None or name in PROJECT_SCHEMAS
    return True


def include_object(obj, name, type_, reflected, compare_to):
    # Alembic's own bookkeeping table is not part of the ORM metadata.
    if type_ == "table" and reflected and name == "alembic_version":
        return False
    return True


def _configure_kwargs() -> dict:
    return {
        "target_metadata": target_metadata,
        "include_schemas": True,
        "include_name": include_name,
        "include_object": include_object,
        "compare_type": True,
        "compare_server_default": True,
        "version_table_schema": VERSION_TABLE_SCHEMA,
    }


def run_migrations_offline() -> None:
    """Render SQL without connecting (no credentials needed)."""
    context.configure(
        url="postgresql+psycopg://",
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        **_configure_kwargs(),
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    url = get_database_url()
    if _command_name() not in READ_ONLY_COMMANDS:
        assert_migration_allowed(url)

    engine = create_engine(url, poolclass=pool.NullPool)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, **_configure_kwargs())
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
