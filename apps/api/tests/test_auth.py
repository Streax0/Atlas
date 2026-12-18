from fastapi.testclient import TestClient
from sqlalchemy import select

from atlas_api.db import get_engine
from atlas_api.models import User
from tests.conftest import csrf_headers

PASSWORD = "correct-horse-1"


def register(client: TestClient, email: str = "ania@example.com", password: str = PASSWORD):
    return client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
        headers=csrf_headers(client),
    )


def test_register_success_and_duplicate_email(client: TestClient) -> None:
    first = register(client)
    assert first.status_code == 201
    assert first.json()["email"] == "ania@example.com"
    assert "password" not in first.text
    duplicate = register(client, email="Ania@example.com")
    assert duplicate.status_code == 409
    assert duplicate.json()["fields"]["email"]
    engine = get_engine()
    with engine.connect() as connection:
        stored = connection.execute(select(User.password_hash)).scalar_one()
    assert stored != PASSWORD
    assert stored.startswith("$argon2")


def test_register_rejects_short_password(client: TestClient) -> None:
    response = register(client, password="short")
    assert response.status_code == 422


def test_login_sets_cookie_and_hides_reason(client: TestClient) -> None:
    assert register(client).status_code == 201
    client.cookies.clear()
    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": "wrong-password-1"},
        headers=csrf_headers(client),
    )
    missing = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "wrong-password-1"},
        headers=csrf_headers(client),
    )
    assert bad.status_code == 401
    assert missing.status_code == 401
    assert bad.json()["message"] == missing.json()["message"]
    ok = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert ok.status_code == 200
    cookie = ok.headers.get("set-cookie", "")
    assert "atlas_session=" in cookie
    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "ania@example.com"


def test_session_cookie_flags(client: TestClient) -> None:
    response = register(client)
    cookies = response.headers.get_list("set-cookie")
    session_cookie = next(item for item in cookies if item.startswith("atlas_session="))
    assert "HttpOnly" in session_cookie
    assert "SameSite=lax" in session_cookie or "SameSite=Lax" in session_cookie
    assert "Secure" not in session_cookie


def test_session_cookie_secure_when_configured(monkeypatch, client: TestClient) -> None:
    from atlas_api.config import get_settings
    from atlas_api.db import reset_engine
    from atlas_api.main import create_app

    monkeypatch.setenv("ATLAS_COOKIE_SECURE", "true")
    get_settings.cache_clear()
    reset_engine()
    secure_client = TestClient(create_app(), base_url="https://testserver")
    response = secure_client.post(
        "/api/v1/auth/register",
        json={"email": "secure@example.com", "password": PASSWORD},
        headers=csrf_headers(secure_client),
    )
    assert response.status_code == 201
    session_cookie = next(
        item
        for item in response.headers.get_list("set-cookie")
        if item.startswith("atlas_session=")
    )
    assert "Secure" in session_cookie
    monkeypatch.setenv("ATLAS_COOKIE_SECURE", "false")
    get_settings.cache_clear()
    reset_engine()


def test_logout_rejects_old_cookie(client: TestClient) -> None:
    assert register(client).status_code == 201
    old = client.cookies.get("atlas_session")
    assert old
    logout = client.post("/api/v1/auth/logout", headers=csrf_headers(client))
    assert logout.status_code == 204
    client.cookies.set("atlas_session", old)
    denied = client.get("/api/v1/auth/me")
    assert denied.status_code == 401


def test_login_throttle_blocks_repeated_failures(client: TestClient) -> None:
    assert register(client).status_code == 201
    client.cookies.clear()
    last = None
    for _ in range(5):
        last = client.post(
            "/api/v1/auth/login",
            json={"email": "ania@example.com", "password": "wrong-password-1"},
            headers=csrf_headers(client),
        )
        assert last.status_code == 401
    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert blocked.status_code == 429


def test_successful_login_resets_throttle(client: TestClient) -> None:
    assert register(client).status_code == 201
    client.cookies.clear()
    for _ in range(4):
        failed = client.post(
            "/api/v1/auth/login",
            json={"email": "ania@example.com", "password": "wrong-password-1"},
            headers=csrf_headers(client),
        )
        assert failed.status_code == 401
    ok = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert ok.status_code == 200
    client.cookies.clear()
    again = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": "wrong-password-1"},
        headers=csrf_headers(client),
    )
    assert again.status_code == 401


def test_forwarded_for_does_not_bypass_throttle(client: TestClient) -> None:
    assert register(client).status_code == 201
    client.cookies.clear()
    for index in range(5):
        failed = client.post(
            "/api/v1/auth/login",
            json={"email": "ania@example.com", "password": "wrong-password-1"},
            headers={**csrf_headers(client), "X-Forwarded-For": f"203.0.113.{index}"},
        )
        assert failed.status_code == 401
    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": PASSWORD},
        headers={**csrf_headers(client), "X-Forwarded-For": "203.0.113.99"},
    )
    assert blocked.status_code == 429


def test_csrf_required_for_mutation(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "ania@example.com", "password": PASSWORD},
    )
    assert response.status_code == 403
    assert response.json()["code"] == "csrf_rejected"


def test_login_issues_new_session_cookie(client: TestClient) -> None:
    first = register(client)
    first_cookie = first.cookies.get("atlas_session")
    client.cookies.clear()
    second = client.post(
        "/api/v1/auth/login",
        json={"email": "ania@example.com", "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert second.status_code == 200
    new_cookie = second.cookies.get("atlas_session")
    assert new_cookie != first_cookie
    client.cookies.clear()
    client.cookies.set("atlas_session", first_cookie or "")
    replay = client.get("/api/v1/auth/me")
    assert replay.status_code == 401
    client.cookies.clear()
    client.cookies.set("atlas_session", new_cookie or "")
    fresh = client.get("/api/v1/auth/me")
    assert fresh.status_code == 200


def test_caller_chosen_csrf_is_rejected(client: TestClient) -> None:
    client.cookies.set("atlas_csrf", "attacker-chosen-token")
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "ania@example.com", "password": PASSWORD},
        headers={"X-CSRF-Token": "attacker-chosen-token"},
    )
    assert response.status_code == 403
    assert response.json()["code"] == "csrf_rejected"


def test_production_forces_secure_cookie(monkeypatch, client: TestClient) -> None:
    from atlas_api.config import get_settings
    from atlas_api.db import reset_engine
    from atlas_api.main import create_app

    monkeypatch.setenv("ATLAS_ENV", "production")
    monkeypatch.setenv("ATLAS_COOKIE_SECURE", "false")
    get_settings.cache_clear()
    reset_engine()
    secure_client = TestClient(create_app(), base_url="https://testserver")
    response = secure_client.post(
        "/api/v1/auth/register",
        json={"email": "prod@example.com", "password": PASSWORD},
        headers=csrf_headers(secure_client),
    )
    assert response.status_code == 201
    session_cookie = next(
        item
        for item in response.headers.get_list("set-cookie")
        if item.startswith("atlas_session=")
    )
    assert "Secure" in session_cookie
    monkeypatch.setenv("ATLAS_ENV", "test")
    get_settings.cache_clear()
    reset_engine()
