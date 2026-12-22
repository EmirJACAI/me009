import pytest

from app.core.config import Settings

pytestmark = pytest.mark.unit

ENV_VARS = [
    "ME009_DATABASE_URL", "ME009_DB_USER", "ME009_DB_PASSWORD",
    "ME009_DB_HOST", "ME009_DB_PORT", "ME009_DB_NAME",
]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_missing_credentials_raise_clear_error():
    with pytest.raises(RuntimeError, match="ME009_DB_PASSWORD"):
        Settings(_env_file=None).sqlalchemy_url()


def test_default_database_is_main_database_name():
    assert Settings(_env_file=None).database_name == "me009"


def test_url_is_built_from_parts_and_password_is_hidden(monkeypatch):
    monkeypatch.setenv("ME009_DB_PASSWORD", "p@ss/word")
    settings = Settings(_env_file=None)
    url = settings.sqlalchemy_url()
    assert url.password == "p@ss/word"
    assert "p@ss/word" not in repr(settings)
    assert "p@ss/word" not in url.render_as_string()


def test_full_url_takes_precedence(monkeypatch):
    monkeypatch.setenv("ME009_DATABASE_URL", "postgresql+psycopg://u:p@h:1/x_test")
    monkeypatch.setenv("ME009_DB_PASSWORD", "ignored")
    assert Settings(_env_file=None).sqlalchemy_url() == "postgresql+psycopg://u:p@h:1/x_test"
