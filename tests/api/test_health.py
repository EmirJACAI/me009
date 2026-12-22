import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.main import app

client = TestClient(app)


@pytest.mark.api
def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.api
def test_health_db_returns_503_when_database_unreachable(monkeypatch):
    # Port 1 is closed: a real connection attempt fails fast.
    dead = create_engine(
        "postgresql+psycopg://nobody:nopass@127.0.0.1:1/none",
        connect_args={"connect_timeout": 1},
    )
    monkeypatch.setattr("app.api.health.get_engine", lambda: dead)
    response = client.get("/health/db")
    assert response.status_code == 503


@pytest.mark.api
def test_health_db_returns_503_when_not_configured(monkeypatch):
    def not_configured():
        raise RuntimeError("database password is not configured")

    monkeypatch.setattr("app.api.health.get_engine", not_configured)
    response = client.get("/health/db")
    assert response.status_code == 503


@pytest.mark.api
@pytest.mark.integration
def test_health_db_ok_with_real_database(monkeypatch, test_database_url):
    engine = create_engine(test_database_url)
    monkeypatch.setattr("app.api.health.get_engine", lambda: engine)
    try:
        response = client.get("/health/db")
    finally:
        engine.dispose()
    assert response.status_code == 200
