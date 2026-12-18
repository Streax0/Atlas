from fastapi.testclient import TestClient

from tests.conftest import csrf_headers

PASSWORD = "correct-horse-1"


def _register(client: TestClient, email: str) -> None:
    client.cookies.clear()
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert response.status_code == 201


def test_user_b_cannot_read_user_a_workspace(client: TestClient) -> None:
    _register(client, "a@example.com")
    workspace_a = client.get("/api/v1/workspaces/current")
    assert workspace_a.status_code == 200
    workspace_id = workspace_a.json()["id"]
    name_a = workspace_a.json()["name"]

    _register(client, "b@example.com")
    denied = client.get(f"/api/v1/workspaces/{workspace_id}")
    assert denied.status_code == 404
    assert denied.json()["code"] == "not_found"
    assert name_a not in denied.text
    assert workspace_id not in denied.text
    current_b = client.get("/api/v1/workspaces/current")
    assert current_b.status_code == 200
    assert current_b.json()["id"] != workspace_id


def test_body_user_id_does_not_change_owner(client: TestClient) -> None:
    _register(client, "a@example.com")
    user_a = client.get("/api/v1/auth/me").json()["id"]
    workspace_a = client.get("/api/v1/workspaces/current").json()

    _register(client, "b@example.com")
    user_b = client.get("/api/v1/auth/me").json()["id"]
    patched = client.patch(
        f"/api/v1/workspaces/{workspace_a['id']}",
        json={"name": "Przejęty", "user_id": user_b},
        headers=csrf_headers(client),
    )
    assert patched.status_code == 404

    client.cookies.clear()
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "a@example.com", "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert login.status_code == 200
    own = client.patch(
        f"/api/v1/workspaces/{workspace_a['id']}",
        json={"name": "Notatki Ani", "user_id": user_b},
        headers=csrf_headers(client),
    )
    assert own.status_code == 200
    assert own.json()["name"] == "Notatki Ani"
    still = client.get(f"/api/v1/workspaces/{workspace_a['id']}")
    assert still.status_code == 200
    me = client.get("/api/v1/auth/me")
    assert me.json()["id"] == user_a


def test_unauthenticated_workspace_is_denied(client: TestClient) -> None:
    response = client.get("/api/v1/workspaces/current")
    assert response.status_code == 401
