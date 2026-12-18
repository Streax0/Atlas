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
        "/api/v1/workspace/tree",
        "/api/v1/folders",
        "/api/v1/pages",
        "/api/v1/pages/{page_id}",
        "/api/v1/search",
        "/api/v1/trash",
        "/health",
        "/ready",
    ):
        assert path in paths


def test_oversized_json_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/login",
        content=b"x" * 1_048_577,
        headers={"Content-Type": "application/json", "Content-Length": "1048577"},
    )
    assert response.status_code == 413
    assert response.json()["code"] == "payload_too_large"
