import pytest

from app.db.migration_guard import (
    CONFIRM_ENV_VAR,
    MigrationGuardError,
    assert_migration_allowed,
)

pytestmark = pytest.mark.unit

BASE = "postgresql+psycopg://user:s3cretpw@localhost:5432/"


def test_test_database_is_allowed():
    assert_migration_allowed(BASE + "me009_migration_test", environ={})


def test_main_database_is_refused_without_confirmation():
    with pytest.raises(MigrationGuardError) as exc:
        assert_migration_allowed(BASE + "me009", environ={})
    assert "me009" in str(exc.value)
    assert "s3cretpw" not in str(exc.value)  # password must never leak


def test_confirmation_must_match_exact_database_name():
    with pytest.raises(MigrationGuardError):
        assert_migration_allowed(BASE + "me009", environ={CONFIRM_ENV_VAR: "other"})
    assert_migration_allowed(BASE + "me009", environ={CONFIRM_ENV_VAR: "me009"})


def test_missing_database_name_is_refused():
    with pytest.raises(MigrationGuardError):
        assert_migration_allowed("postgresql+psycopg://user:pw@localhost/", environ={})
