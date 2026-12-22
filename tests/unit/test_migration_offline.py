"""Migration checks that need no database: offline SQL rendering and the guard."""

import io

import pytest
from alembic import command

pytestmark = pytest.mark.unit


def test_offline_sql_renders_all_objects(alembic_config):
    cfg = alembic_config()
    cfg.output_buffer = io.StringIO()
    command.upgrade(cfg, "head", sql=True)
    sql = cfg.output_buffer.getvalue()
    assert sql.count("CREATE SCHEMA") == 11
    assert sql.count("CREATE TABLE") == 50 + 1  # 50 project tables + alembic_version
    assert "CREATE TABLE public.alembic_version" in sql


def test_upgrade_sql_never_drops_tables_or_deletes_rows(alembic_config):
    cfg = alembic_config()
    cfg.output_buffer = io.StringIO()
    command.upgrade(cfg, "head", sql=True)
    sql = cfg.output_buffer.getvalue().upper()
    for forbidden in ("DROP TABLE", "DROP COLUMN", "DROP SCHEMA", "DELETE FROM", "TRUNCATE TABLE"):
        assert forbidden not in sql, forbidden


def test_online_upgrade_is_refused_for_non_test_database(alembic_config, monkeypatch):
    monkeypatch.delenv("ME009_CONFIRM_MIGRATE_DB", raising=False)
    # Port 1 is closed: the guard must refuse *before* any connection attempt.
    cfg = alembic_config("postgresql+psycopg://u:pw@127.0.0.1:1/me009")
    with pytest.raises(RuntimeError, match="Refusing to migrate"):
        command.upgrade(cfg, "head")
