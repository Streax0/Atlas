from fastapi.testclient import TestClient


def test_openapi_lists_stage1_auth_and_workspace_paths(client: TestClient) -> None:
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    for path in (
        "/api/v1/auth/csrf",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/logout",
        "/api/v1/auth/me",
        "/api/v1/workspaces/current",
        "/api/v1/workspaces/{workspace_id}",
        "/health",
        "/ready",
    ):
        assert path in paths


def test_oversized_json_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/login",
        content=b"x" * 70000,
        headers={"Content-Type": "application/json", "Content-Length": "70000"},
    )
    assert response.status_code == 413
    assert response.json()["code"] == "payload_too_large"
