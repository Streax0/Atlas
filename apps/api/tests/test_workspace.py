from fastapi.testclient import TestClient
from sqlalchemy import func, select, text

from atlas_api.db import get_engine
from atlas_api.models import Page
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


def _post(client: TestClient, path: str, body: dict | None = None) -> object:
    return client.post(path, json=body or {}, headers=csrf_headers(client))


def _doc(text_value: str, extra: list[dict] | None = None) -> dict:
    content: list[dict] = [{"type": "paragraph", "content": [{"type": "text", "text": text_value}]}]
    if extra:
        content.extend(extra)
    return {"type": "doc", "content": content}


def _save(
    client: TestClient,
    page_id: str,
    version: int,
    title: str,
    text_value: str,
    key: str,
    extra: list[dict] | None = None,
) -> object:
    return client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "base_version": version,
            "idempotency_key": key,
            "title": title,
            "content": _doc(text_value, extra),
        },
        headers=csrf_headers(client),
    )


def test_folder_page_block_crud_and_other_user_denied(client: TestClient) -> None:
    _register(client, "owner@example.com")
    folder = _post(client, "/api/v1/folders", {"name": "Algebra"})
    assert folder.status_code == 201
    folder_id = folder.json()["id"]
    renamed = client.patch(
        f"/api/v1/folders/{folder_id}",
        json={"name": "Algebra liniowa"},
        headers=csrf_headers(client),
    )
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "Algebra liniowa"
    child = _post(client, "/api/v1/folders", {"name": "Macierze", "parent_id": folder_id})
    assert child.status_code == 201
    moved = client.patch(
        f"/api/v1/folders/{child.json()['id']}",
        json={"parent_id": None},
        headers=csrf_headers(client),
    )
    assert moved.status_code == 200
    assert moved.json()["parent_id"] is None

    page = _post(
        client,
        "/api/v1/pages",
        {"title": "Wyznacznik", "folder_id": folder_id},
    )
    assert page.status_code == 201
    page_id = page.json()["id"]
    saved = _save(
        client,
        page_id,
        1,
        "Wyznacznik",
        "Wzór na wyznacznik",
        "save-key-0001",
        extra=[
            {
                "type": "codeBlock",
                "attrs": {"language": "python"},
                "content": [{"type": "text", "text": "print(1)"}],
            },
            {"type": "blockMath", "attrs": {"latex": "a^2+b^2=c^2"}},
        ],
    )
    assert saved.status_code == 200
    body = saved.json()
    assert body["version"] == 2
    assert [block["block_type"] for block in body["blocks"]] == [
        "paragraph",
        "codeBlock",
        "blockMath",
    ]
    reordered = _save(
        client,
        page_id,
        2,
        "Wyznacznik",
        "Wzór na wyznacznik",
        "save-key-0002",
        extra=[
            {"type": "blockMath", "attrs": {"latex": "a^2+b^2=c^2"}},
            {
                "type": "codeBlock",
                "attrs": {"language": "python"},
                "content": [{"type": "text", "text": "print(1)"}],
            },
        ],
    )
    assert reordered.status_code == 200
    assert [block["block_type"] for block in reordered.json()["blocks"]] == [
        "paragraph",
        "blockMath",
        "codeBlock",
    ]

    engine = get_engine()
    with engine.connect() as connection:
        title = connection.execute(
            text("SELECT title FROM pages WHERE id = :id"), {"id": page_id}
        ).scalar()
        block_count = connection.execute(
            text("SELECT count(*) FROM blocks WHERE page_id = :id"), {"id": page_id}
        ).scalar()
    assert title == "Wyznacznik"
    assert block_count == 3

    _register(client, "other@example.com")
    assert client.get(f"/api/v1/pages/{page_id}").status_code == 404
    denied_save = _save(client, page_id, 3, "Kradzież", "nie", "save-key-0003")
    assert denied_save.status_code == 404
    assert client.get(f"/api/v1/folders/{folder_id}").status_code in {404, 405}
    denied_folder = client.patch(
        f"/api/v1/folders/{folder_id}",
        json={"name": "Cudzy"},
        headers=csrf_headers(client),
    )
    assert denied_folder.status_code == 404
    tree = client.get("/api/v1/workspace/tree")
    assert tree.status_code == 200
    assert tree.json()["pages"] == []
    assert "Wyznacznik" not in tree.text


def test_autosave_retry_keeps_acknowledged_text(client: TestClient) -> None:
    _register(client, "save@example.com")
    page_id = _post(client, "/api/v1/pages", {"title": "Notatka"}).json()["id"]
    first = _save(client, page_id, 1, "Notatka", "Tekst zapisany", "retry-key-01")
    assert first.status_code == 200
    replay = _save(client, page_id, 1, "Notatka", "Tekst zapisany", "retry-key-01")
    assert replay.status_code == 200
    assert replay.json()["version"] == first.json()["version"]
    assert replay.json()["plain_text"] == "Tekst zapisany"
    loaded = client.get(f"/api/v1/pages/{page_id}")
    assert loaded.json()["plain_text"] == "Tekst zapisany"
    assert loaded.json()["version"] == 2
    later = _save(client, page_id, 2, "Notatka", "nowszy zapis", "retry-key-02")
    assert later.status_code == 200
    stale_replay = _save(client, page_id, 1, "Notatka", "Tekst zapisany", "retry-key-01")
    assert stale_replay.status_code == 409
    assert stale_replay.json()["code"] == "version_conflict"
    assert stale_replay.json()["current"]["plain_text"] == "nowszy zapis"


def test_two_writers_get_explicit_conflict(client: TestClient) -> None:
    _register(client, "tabs@example.com")
    page_id = _post(client, "/api/v1/pages", {"title": "Karty"}).json()["id"]
    first = _save(client, page_id, 1, "Karty", "wersja z karty A", "tab-a-key-01")
    assert first.status_code == 200
    second = _save(client, page_id, 1, "Karty", "wersja z karty B", "tab-b-key-01")
    assert second.status_code == 409
    assert second.json()["code"] == "version_conflict"
    assert second.json()["current"]["plain_text"] == "wersja z karty A"
    loaded = client.get(f"/api/v1/pages/{page_id}")
    assert loaded.json()["plain_text"] == "wersja z karty A"
    assert "wersja z karty B" not in loaded.json()["plain_text"]


def test_version_restore_trash_and_undo(client: TestClient) -> None:
    _register(client, "hist@example.com")
    page = _post(client, "/api/v1/pages", {"title": "Historia"})
    page_id = page.json()["id"]
    saved = _save(client, page_id, 1, "Historia", "pierwszy zapis", "hist-key-001")
    assert saved.status_code == 200
    saved2 = _save(client, page_id, 2, "Historia", "drugi zapis", "hist-key-002")
    assert saved2.status_code == 200
    versions = client.get(f"/api/v1/pages/{page_id}/versions")
    assert versions.status_code == 200
    assert [item["version"] for item in versions.json()] == [3, 2, 1]
    older = next(item for item in versions.json() if item["version"] == 2)
    restored = client.post(
        f"/api/v1/pages/{page_id}/versions/{older['id']}/restore",
        json={"base_version": 3},
        headers=csrf_headers(client),
    )
    assert restored.status_code == 200
    assert restored.json()["plain_text"] == "pierwszy zapis"
    assert restored.json()["version"] == 4
    undone = client.post(
        f"/api/v1/pages/{page_id}/undo",
        json={"base_version": 4},
        headers=csrf_headers(client),
    )
    assert undone.status_code == 200
    assert undone.json()["plain_text"] == "drugi zapis"
    assert undone.json()["version"] == 5

    trashed = client.delete(f"/api/v1/pages/{page_id}", headers=csrf_headers(client))
    assert trashed.status_code == 200
    assert client.get(f"/api/v1/pages/{page_id}").status_code == 404
    trash = client.get("/api/v1/trash")
    assert any(item["id"] == page_id for item in trash.json()["pages"])
    back = _post(client, f"/api/v1/pages/{page_id}/restore")
    assert back.status_code == 200
    assert back.json()["id"] == page_id
    assert client.get(f"/api/v1/pages/{page_id}").status_code == 200


def test_backlinks_and_shared_placement(client: TestClient) -> None:
    _register(client, "links@example.com")
    folder_a = _post(client, "/api/v1/folders", {"name": "A"}).json()["id"]
    folder_b = _post(client, "/api/v1/folders", {"name": "B"}).json()["id"]
    target = _post(client, "/api/v1/pages", {"title": "Cel", "folder_id": folder_a}).json()
    source = _post(client, "/api/v1/pages", {"title": "Źródło"}).json()
    linked = _save(
        client,
        source["id"],
        1,
        "Źródło",
        "patrz",
        "link-key-001",
        extra=[
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "pageLink",
                        "attrs": {"pageId": target["id"], "label": "Cel"},
                    }
                ],
            }
        ],
    )
    assert linked.status_code == 200
    backlinks = client.get(f"/api/v1/pages/{target['id']}").json()["backlinks"]
    assert backlinks == [{"page_id": source["id"], "title": "Źródło"}]
    cleared = _save(client, source["id"], 2, "Źródło", "bez odnośnika", "link-key-002")
    assert cleared.status_code == 200
    assert client.get(f"/api/v1/pages/{target['id']}").json()["backlinks"] == []

    placed = _post(
        client,
        f"/api/v1/pages/{target['id']}/placements",
        {"folder_id": folder_b},
    )
    assert placed.status_code == 200
    assert folder_b in placed.json()["placements"]
    engine = get_engine()
    with engine.connect() as connection:
        count = connection.execute(
            select(func.count()).select_from(Page).where(Page.title == "Cel")
        ).scalar()
    assert count == 1
    tree = client.get("/api/v1/workspace/tree").json()
    assert {"page_id": target["id"], "folder_id": folder_b} in tree["placements"]

    _register(client, "links-b@example.com")
    assert client.get(f"/api/v1/pages/{target['id']}").status_code == 404
    stolen = client.get("/api/v1/search", params={"q": "Cel"})
    assert stolen.status_code == 200
    assert stolen.json()["hits"] == []


def test_search_owner_filter_empty_and_miss(client: TestClient) -> None:
    _register(client, "search-a@example.com")
    page_id = _post(client, "/api/v1/pages", {"title": "Całka"}).json()["id"]
    saved = _save(client, page_id, 1, "Całka", "całka oznaczona z granicami", "search-key-01")
    assert saved.status_code == 200
    hit = client.get("/api/v1/search", params={"q": "całka"})
    assert hit.status_code == 200
    assert hit.json()["hits"][0]["page_id"] == page_id
    assert "<b>" not in hit.json()["hits"][0]["snippet"]
    miss = client.get("/api/v1/search", params={"q": "nieistniejacyterminxyz"})
    assert miss.status_code == 200
    assert miss.json()["hits"] == []
    empty = client.get("/api/v1/search", params={"q": "   "})
    assert empty.status_code == 422
    injected = client.get("/api/v1/search", params={"q": "całka'; drop table pages;--"})
    assert injected.status_code == 200
    still = client.get(f"/api/v1/pages/{page_id}")
    assert still.status_code == 200

    _register(client, "search-b@example.com")
    other = client.get("/api/v1/search", params={"q": "całka"})
    assert other.status_code == 200
    assert other.json()["hits"] == []
    assert page_id not in other.text


def test_search_snippet_hides_formula_and_code_source(client: TestClient) -> None:
    _register(client, "search-formula@example.com")
    page_id = _post(client, "/api/v1/pages", {"title": "Wzory"}).json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "base_version": 1,
            "idempotency_key": "search-formula-01",
            "title": "Wzory",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": "Energia spoczynkowa"}],
                    },
                    {"type": "blockMath", "attrs": {"latex": "E=mc^2"}},
                    {"type": "blockMath", "attrs": {"latex": "\\notacommand{"}},
                    {
                        "type": "codeBlock",
                        "content": [{"type": "text", "text": "print(1)"}],
                    },
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    hit = client.get("/api/v1/search", params={"q": "Energia"})
    assert hit.status_code == 200
    snippet = hit.json()["hits"][0]["snippet"]
    assert "Energia spoczynkowa" in snippet
    assert "\\notacommand" not in snippet
    assert "print(1)" not in snippet
    assert "Nie udało się wyświetlić formuły." in snippet
    code_hit = client.get("/api/v1/search", params={"q": "print"})
    assert code_hit.status_code == 200
    assert code_hit.json()["hits"][0]["page_id"] == page_id
    assert "print(1)" not in code_hit.json()["hits"][0]["snippet"]


def test_search_keeps_a_word_split_by_bold(client: TestClient) -> None:
    _register(client, "search-bold@example.com")
    page_id = _post(client, "/api/v1/pages", {"title": "Ruch"}).json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "base_version": 1,
            "idempotency_key": "search-bold-01",
            "title": "Ruch",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": "Drug",
                                "marks": [{"type": "bold"}],
                            },
                            {"type": "text", "text": "i akapit."},
                        ],
                    }
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200
    assert saved.json()["plain_text"] == "Drugi akapit."
    hit = client.get("/api/v1/search", params={"q": "Drugi akapit"})
    assert hit.status_code == 200
    assert hit.json()["hits"][0]["page_id"] == page_id


def test_folder_restore_keeps_earlier_trash_and_shared_placement(client: TestClient) -> None:
    _register(client, "trash-rules@example.com")
    folder_a = _post(client, "/api/v1/folders", {"name": "Folder A"}).json()["id"]
    folder_b = _post(client, "/api/v1/folders", {"name": "Folder B"}).json()["id"]
    early = _post(client, "/api/v1/pages", {"title": "Wczesny kosz", "folder_id": folder_a}).json()[
        "id"
    ]
    shared = _post(client, "/api/v1/pages", {"title": "Wspólna", "folder_id": folder_a}).json()[
        "id"
    ]
    placed = _post(client, f"/api/v1/pages/{shared}/placements", {"folder_id": folder_b})
    assert placed.status_code == 200
    assert client.delete(f"/api/v1/pages/{early}", headers=csrf_headers(client)).status_code == 200
    trashed = client.delete(f"/api/v1/folders/{folder_a}", headers=csrf_headers(client))
    assert trashed.status_code == 200
    kept = client.get(f"/api/v1/pages/{shared}")
    assert kept.status_code == 200
    assert kept.json()["folder_id"] == folder_b
    restored = _post(client, f"/api/v1/folders/{folder_a}/restore")
    assert restored.status_code == 200
    assert client.get(f"/api/v1/pages/{early}").status_code == 404
    assert client.get(f"/api/v1/pages/{shared}").status_code == 200


def test_invalid_document_and_folder_cycle_rejected(client: TestClient) -> None:
    _register(client, "edges@example.com")
    page_id = _post(client, "/api/v1/pages", {"title": "Krawędzie"}).json()["id"]
    bad = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "base_version": 1,
            "idempotency_key": "bad-doc-key",
            "title": "Krawędzie",
            "content": {"type": "doc", "content": [{"type": "script", "text": "x"}]},
        },
        headers=csrf_headers(client),
    )
    assert bad.status_code == 422
    folder = _post(client, "/api/v1/folders", {"name": "Korzeń"}).json()
    child = _post(client, "/api/v1/folders", {"name": "Liść", "parent_id": folder["id"]}).json()
    cycle = client.patch(
        f"/api/v1/folders/{folder['id']}",
        json={"parent_id": child["id"]},
        headers=csrf_headers(client),
    )
    assert cycle.status_code == 422
    missing_csrf = client.post("/api/v1/pages", json={"title": "Bez CSRF"})
    assert missing_csrf.status_code == 403
