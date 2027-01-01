"""Configuration fails closed and never silently selects an alternative DB."""

import os

import pytest
from fastapi.testclient import TestClient

from app.db.connection import database_url
from app.main import create_app


@pytest.fixture(autouse=True)
def no_pg_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in tuple(os.environ):
        if key.upper().startswith("PG"):
            monkeypatch.delenv(key)


@pytest.mark.parametrize(
    "value",
    [
        "",
        "sqlite:///x",
        "postgresql+psycopg://localhost/db",
        "postgresql+psycopg://dummy:@localhost:5432/db",
        "postgresql+psycopg://dummy:%20@localhost:5432/db",
        "postgresql+psycopg://dummy:dummy@localhost:0/db",
        "postgresql+psycopg://dummy:dummy@localhost:65536/db",
        "postgresql+psycopg://dummy:dummy@localhost:5432/db?host=elsewhere",
        "postgresql+psycopg://dummy:dummy@localhost:5432/db?hostaddr=192.0.2.1",
        "postgresql+psycopg://dummy:dummy@localhost,elsewhere:5432/db",
    ],
)
def test_reject_invalid_config(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("DATABASE_URL", value)
    with pytest.raises(ValueError, match="PostgreSQL"):
        database_url()
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 503
        assert response.content == b""
        assert response.headers["Cache-Control"] == "no-store"
        assert "Set-Cookie" not in response.headers


def test_explicit_url_and_migration_separation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://dummy:dummy@127.0.0.1:5432/dummy")
    monkeypatch.delenv("MIGRATION_DATABASE_URL", raising=False)
    assert database_url().database == "dummy"
    with pytest.raises(ValueError, match="PostgreSQL"):
        database_url("MIGRATION_DATABASE_URL")


@pytest.mark.parametrize("key", ["PGHOSTADDR", "PGSERVICE", "PGOPTIONS", "PGSSLMODE"])
def test_reject_ambient_pg_settings(monkeypatch: pytest.MonkeyPatch, key: str) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://dummy:dummy@127.0.0.1:5432/dummy")
    monkeypatch.setenv(key, "synthetic")
    with pytest.raises(ValueError, match="ambient PG variables"):
        database_url()
    with TestClient(create_app()) as client:
        assert client.get("/api/v1/health").status_code == 503
