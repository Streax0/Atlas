import os
import subprocess
from pathlib import Path

from sqlalchemy import create_engine, inspect, text

API_DIR = Path(__file__).resolve().parents[1]
MIGRATE_URL = "postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas_migrate"


def _ensure_migrate_db() -> None:
    admin = create_engine("postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas_test")
    with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        exists = connection.execute(
            text("SELECT 1 FROM pg_database WHERE datname = 'atlas_migrate'")
        ).scalar()
        if not exists:
            connection.execute(text("CREATE DATABASE atlas_migrate OWNER atlas"))
    admin.dispose()


def test_migration_upgrade_and_rollback_on_empty_database() -> None:
    _ensure_migrate_db()
    env = os.environ.copy()
    env["DATABASE_URL"] = MIGRATE_URL
    alembic = str(API_DIR / ".venv/bin/alembic")
    subprocess.run([alembic, "downgrade", "base"], cwd=API_DIR, env=env, check=False)
    subprocess.run([alembic, "upgrade", "head"], cwd=API_DIR, env=env, check=True)
    engine = create_engine(MIGRATE_URL)
    tables = set(inspect(engine).get_table_names())
    assert {
        "users",
        "sessions",
        "workspaces",
        "login_throttles",
        "audit_events",
        "csrf_challenges",
        "folders",
        "pages",
        "blocks",
        "page_versions",
        "page_links",
        "page_placements",
        "page_save_receipts",
        "ai_provider_configs",
        "ai_requests",
        "usage_ledger",
        "ai_proposals",
    } <= tables
    inspector = inspect(engine)
    for table in (
        "sessions",
        "workspaces",
        "audit_events",
        "folders",
        "pages",
        "blocks",
        "page_versions",
        "page_links",
        "page_placements",
        "page_save_receipts",
        "ai_provider_configs",
        "ai_requests",
        "usage_ledger",
        "ai_proposals",
    ):
        columns = {column["name"]: column for column in inspector.get_columns(table)}
        assert "user_id" in columns
        if table != "audit_events":
            assert columns["user_id"]["nullable"] is False
    subprocess.run([alembic, "downgrade", "base"], cwd=API_DIR, env=env, check=True)
    tables_after = set(inspect(engine).get_table_names())
    assert "users" not in tables_after
    subprocess.run([alembic, "upgrade", "head"], cwd=API_DIR, env=env, check=True)
    engine.dispose()
