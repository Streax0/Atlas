import logging
import os

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas_test",
)

from atlas_api.db import reset_engine
from atlas_api.main import create_app


@pytest.fixture()
def client() -> TestClient:
    reset_engine()
    return TestClient(create_app())


def test_health_returns_ok_and_request_id(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["request_id"]
    assert response.headers["X-Request-Id"] == body["request_id"]


def test_health_echoes_incoming_request_id(client: TestClient) -> None:
    response = client.get("/health", headers={"X-Request-Id": "req-stage1-health"})
    assert response.status_code == 200
    assert response.json()["request_id"] == "req-stage1-health"
    assert response.headers["X-Request-Id"] == "req-stage1-health"


def test_ready_ok_when_database_reachable(client: TestClient) -> None:
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_ready_fails_when_database_down(monkeypatch: pytest.MonkeyPatch) -> None:
    reset_engine()
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:1/atlas_missing",
    )
    from atlas_api.config import get_settings

    get_settings.cache_clear()
    reset_engine()
    client = TestClient(create_app())
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    reset_engine()
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas_test",
    )
    get_settings.cache_clear()


def test_request_log_contains_request_id(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="atlas.api"):
        response = client.get("/health", headers={"X-Request-Id": "req-log-1"})
    assert response.status_code == 200
    assert any(getattr(record, "request_id", None) == "req-log-1" for record in caplog.records)
