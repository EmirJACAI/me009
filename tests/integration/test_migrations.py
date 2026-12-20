"""Full migration lifecycle on a throw-away PostgreSQL database."""

import pytest
from alembic import command
from sqlalchemy import create_engine, text

from app.db.schemas import PROJECT_SCHEMAS

pytestmark = pytest.mark.integration

SCHEMA_LIST = ",".join(f"'{s}'" for s in PROJECT_SCHEMAS)


def _scalar(engine, sql):
    with engine.connect() as conn:
        return conn.execute(text(sql)).scalar_one()


def _counts(engine):
    return {
        "schemas": _scalar(engine, f"select count(*) from pg_namespace where nspname in ({SCHEMA_LIST})"),
        "tables": _scalar(engine, f"select count(*) from pg_tables where schemaname in ({SCHEMA_LIST})"),
        "fks": _scalar(
            engine,
            f"select count(*) from information_schema.table_constraints "
            f"where constraint_type='FOREIGN KEY' and table_schema in ({SCHEMA_LIST})",
        ),
        "enums": _scalar(
            engine,
            f"select count(*) from pg_type t join pg_namespace n on n.oid=t.typnamespace "
            f"where t.typtype='e' and n.nspname in ({SCHEMA_LIST})",
        ),
    }


def test_upgrade_downgrade_upgrade_cycle(scratch_database_url, alembic_config):
    cfg = alembic_config(scratch_database_url)
    engine = create_engine(scratch_database_url)
    try:
        command.upgrade(cfg, "head")
        assert _counts(engine) == {"schemas": 11, "tables": 50, "fks": 62, "enums": 17}
        assert _scalar(engine, "select version_num from public.alembic_version") == "p2f_audit_append_only"

        # ORM metadata and database must agree (raises CommandError on drift).
        command.check(cfg)

        command.downgrade(cfg, "base")
        assert _counts(engine) == {"schemas": 0, "tables": 0, "fks": 0, "enums": 0}
        assert _scalar(engine, "select count(*) from public.alembic_version") == 0

        command.upgrade(cfg, "head")
        assert _counts(engine) == {"schemas": 11, "tables": 50, "fks": 62, "enums": 17}
    finally:
        engine.dispose()
