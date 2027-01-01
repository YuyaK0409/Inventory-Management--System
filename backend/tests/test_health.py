"""Initial health contract checks; real database tests are deferred."""

import asyncio
from collections.abc import Awaitable, Callable, Iterator
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response

from app.api.v1 import health
from app.api.v1.health import get_readiness_probe
from app.main import create_app


@pytest.fixture
def application(monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    return create_app()


@pytest.fixture
def client(application: FastAPI) -> Iterator[TestClient]:
    with TestClient(application) as test_client:
        yield test_client


def assert_health(response: Response, expected: int) -> None:
    assert response.status_code == expected
    assert response.content == b""
    assert response.headers["Cache-Control"] == "no-store"
    assert UUID(response.headers["X-Request-ID"]).version == 4
    assert "Set-Cookie" not in response.headers
    assert "content-type" not in response.headers


def test_unconfigured_is_unavailable(client: TestClient) -> None:
    assert_health(client.get("/api/v1/health"), 503)


async def ready() -> bool:
    return True


async def not_ready() -> bool:
    return False


async def broken() -> bool:
    raise RuntimeError("simulated private diagnostic")


async def slow() -> bool:
    await asyncio.sleep(1)
    return True


@pytest.mark.parametrize(
    ("probe", "expected"),
    [(ready, 200), (not_ready, 503), (broken, 503)],
)
def test_probe_result(
    application: FastAPI,
    client: TestClient,
    probe: Callable[[], Awaitable[bool]],
    expected: int,
) -> None:
    application.dependency_overrides[get_readiness_probe] = lambda: probe
    try:
        assert_health(client.get("/api/v1/health"), expected)
    finally:
        application.dependency_overrides.clear()


def test_timeout(application: FastAPI, client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(health, "READINESS_TIMEOUT_SECONDS", 0.01)
    application.dependency_overrides[get_readiness_probe] = lambda: slow
    try:
        assert_health(client.get("/api/v1/health"), 503)
    finally:
        application.dependency_overrides.clear()


def test_request_id_is_generated_per_request(client: TestClient) -> None:
    first = client.get("/api/v1/health", headers={"X-Request-ID": "untrusted"})
    second = client.get("/api/v1/health")
    assert_health(first, 503)
    assert_health(second, 503)
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_missing_route_has_request_id(client: TestClient) -> None:
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert UUID(response.headers["X-Request-ID"]).version == 4


def test_schema_health_contract(application: FastAPI) -> None:
    operation = application.openapi()["paths"]["/api/v1/health"]["get"]
    assert operation["operationId"] == "getHealth"
    assert operation["security"] == []
    for status in ("200", "503"):
        response = operation["responses"][status]
        assert "content" not in response
        assert response["headers"]["Cache-Control"]["schema"]["const"] == "no-store"
        assert response["headers"]["X-Request-ID"]["schema"]["format"] == "uuid"
        assert all(header["required"] for header in response["headers"].values())


def test_unexpected_error_has_safe_problem(
    application: FastAPI, caplog: pytest.LogCaptureFixture
) -> None:
    @application.get("/test-error", include_in_schema=False)
    async def error() -> None:
        raise RuntimeError("simulated private diagnostic")

    with TestClient(application) as test_client:
        response = test_client.get("/test-error")
    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
    assert UUID(response.headers["X-Request-ID"]).version == 4
    assert "simulated private diagnostic" not in response.text
    assert "simulated private diagnostic" not in caplog.text
    assert response.headers["X-Request-ID"] in caplog.text
    assert response.headers["Cache-Control"] == "no-store"
