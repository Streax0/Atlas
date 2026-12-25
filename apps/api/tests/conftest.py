import os
import subprocess
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

os.environ["DATABASE_URL"] = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas_test",
)
os.environ.setdefault("ATLAS_ENV", "test")
os.environ.setdefault("ATLAS_LOGIN_MAX_FAILURES", "5")
os.environ.setdefault("ATLAS_LOGIN_LOCK_MINUTES", "15")
os.environ.setdefault("ATLAS_AI_KEY_SECRET", "test-only-ai-key-secret")
os.environ.setdefault("ATLAS_AI_TIMEOUT_SECONDS", "2")
os.environ.setdefault("ATLAS_AI_RETRY_BACKOFF_MS", "0")
os.environ.setdefault("ATLAS_AI_MAX_REQUESTS_PER_MINUTE", "10")
os.environ.setdefault("ATLAS_MAX_UPLOAD_MB", "1")
os.environ.setdefault("ATLAS_STORAGE_DIR", tempfile.mkdtemp(prefix="atlas-test-storage-"))

from atlas_api.ai.runtime import reset_provider_factory
from atlas_api.db import get_engine, reset_engine
from atlas_api.main import create_app

API_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> Iterator[None]:
    reset_engine()
    env = os.environ.copy()
    subprocess.run(
        [str(API_DIR / ".venv/bin/alembic"), "upgrade", "head"],
        cwd=API_DIR,
        env=env,
        check=True,
    )
    yield


@pytest.fixture()
def client(migrated_database: None) -> Iterator[TestClient]:
    reset_engine()
    engine = get_engine()
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE document_events, document_chunks, documents, jobs, ai_proposals, usage_ledger, ai_requests, ai_provider_configs, page_save_receipts, page_placements, page_links, page_versions, blocks, pages, folders, csrf_challenges, audit_events, workspaces, sessions, login_throttles, users RESTART IDENTITY CASCADE"
            )
        )
    reset_provider_factory()
    with TestClient(create_app()) as test_client:
        yield test_client
    reset_provider_factory()


def csrf_headers(client: TestClient) -> dict[str, str]:
    response = client.get("/api/v1/auth/csrf")
    assert response.status_code == 200
    token = response.json()["csrf_token"]
    return {"X-CSRF-Token": token}
