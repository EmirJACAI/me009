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
    assert sql.count("CREATE SCHEMA") == 10
    assert sql.count("CREATE TABLE") == 44 + 1  # 44 project tables + alembic_version
    assert "CREATE TABLE public.alembic_version" in sql


def test_online_upgrade_is_refused_for_non_test_database(alembic_config, monkeypatch):
    monkeypatch.delenv("ME009_CONFIRM_MIGRATE_DB", raising=False)
    # Port 1 is closed: the guard must refuse *before* any connection attempt.
    cfg = alembic_config("postgresql+psycopg://u:pw@127.0.0.1:1/me009")
    with pytest.raises(RuntimeError, match="Refusing to migrate"):
        command.upgrade(cfg, "head")
