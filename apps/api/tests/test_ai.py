import json
import threading
import time
import uuid
from collections.abc import Callable

from fastapi.testclient import TestClient

from atlas_api.ai.provider import (
    CancelCheck,
    ProviderCapabilities,
    ProviderError,
    ProviderResult,
    estimate_cost_micros,
    price_key,
)
from atlas_api.ai.runtime import request_cancel, set_provider_factory
from atlas_api.ai.service import _run_proposal
from atlas_api.db import session_factory
from atlas_api.models import AIRequest
from tests.conftest import csrf_headers

PASSWORD = "correct-horse-1"
KEY = "local-test-key-9f3a"


class ScriptedProvider:
    name = "openai"
    capabilities = ProviderCapabilities(streaming=False, structured_output=False, embeddings=False)

    def __init__(self) -> None:
        self.calls = 0
        self.seen_keys: list[str] = []
        self.handler: Callable[..., ProviderResult] | None = None
        self.failures: list[ProviderError] = []
        self.hold = threading.Event()
        self.entered = threading.Event()
        self.block = False
        self.after_result: Callable[[], None] | None = None

    def complete(
        self,
        *,
        api_key: str,
        model: str,
        system: str,
        user: str,
        timeout: float,
        cancelled: CancelCheck,
    ) -> ProviderResult:
        self.calls += 1
        self.seen_keys.append(api_key)
        self.entered.set()
        if self.block:
            deadline = time.time() + timeout
            while time.time() < deadline:
                if cancelled():
                    raise ProviderError("cancelled", "Żądanie zostało anulowane.", retryable=False)
                if self.hold.wait(0.05):
                    break
            else:
                raise ProviderError(
                    "provider_timeout", "Dostawca nie odpowiedział w limicie czasu.", retryable=True
                )
        if self.failures:
            raise self.failures.pop(0)
        if self.handler is not None:
            result = self.handler(user)
        else:
            result = ProviderResult(
                text=json.dumps({"title": "Po zmianie", "text": "Nowy tekst strony."}),
                input_tokens=11,
                output_tokens=7,
                model=model,
            )
        if self.after_result is not None:
            self.after_result()
        return result


def _register(client: TestClient, email: str) -> None:
    client.cookies.clear()
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert response.status_code == 201


def _page(client: TestClient, title: str, text: str) -> str:
    created = client.post(
        "/api/v1/pages",
        json={"title": title},
        headers=csrf_headers(client),
    )
    assert created.status_code == 201
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": title,
            "base_version": 1,
            "idempotency_key": f"save-{page_id}",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": text}]}],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200
    return page_id


def _enable(client: TestClient, *, consent: bool = True, key: str | None = KEY) -> None:
    body: dict[str, object] = {"consent_granted": consent}
    if key is not None:
        body["api_key"] = key
    response = client.put("/api/v1/ai/settings", json=body, headers=csrf_headers(client))
    assert response.status_code == 200, response.text


def _wait(client: TestClient, request_id: str) -> dict[str, object]:
    deadline = time.time() + 15
    while time.time() < deadline:
        response = client.get(f"/api/v1/ai/requests/{request_id}")
        assert response.status_code == 200
        body = response.json()
        if body["status"] != "running":
            return body
        time.sleep(0.05)
    raise AssertionError("request stayed running")


def test_consent_defaults_off_and_blocks_provider(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-consent@example.com")
    settings = client.get("/api/v1/ai/settings")
    assert settings.status_code == 200
    assert settings.json()["consent_granted"] is False
    assert settings.json()["recipient"] == "OpenAI"
    assert "tekst strony" in settings.json()["sent_fields"]
    page_id = _page(client, "Notatka", "Tajny tekst")
    blocked = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Skróć"},
        headers=csrf_headers(client),
    )
    assert blocked.status_code == 403
    assert blocked.json()["code"] == "consent_required"
    assert provider.calls == 0


def test_key_never_returned_and_other_user_cannot_read_settings(client: TestClient) -> None:
    _register(client, "ai-owner@example.com")
    _enable(client)
    settings = client.get("/api/v1/ai/settings")
    body = settings.json()
    assert body["key_configured"] is True
    assert body["key_last4"] == "9f3a"
    assert KEY not in settings.text
    assert "ciphertext" not in settings.text
    _register(client, "ai-other@example.com")
    other = client.get("/api/v1/ai/settings")
    assert other.json()["key_configured"] is False
    assert KEY not in other.text


def test_proposal_diff_accept_and_undo(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-proposal@example.com")
    _enable(client)
    page_id = _page(client, "Notatka", "Stary tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Przepisz"},
        headers=csrf_headers(client),
    )
    assert started.status_code == 202
    finished = _wait(client, started.json()["id"])
    assert finished["status"] == "completed"
    assert finished["input_tokens"] == 11
    assert finished["output_tokens"] == 7
    proposal = finished["proposal"]
    assert isinstance(proposal, dict)
    assert proposal["status"] == "pending"
    assert "Stary tekst" in str(proposal["diff_text"])
    assert "Nowy tekst strony." in str(proposal["diff_text"])
    page = client.get(f"/api/v1/pages/{page_id}")
    assert page.json()["plain_text"] == "Stary tekst"
    usage = client.get("/api/v1/ai/usage")
    assert usage.json()["entries"][0]["input_tokens"] == 11
    assert usage.json()["entries"][0]["output_tokens"] == 7
    assert usage.json()["entries"][0]["request_id"] == started.json()["id"]
    assert usage.json()["entries"][0]["cost_micros"] == 6
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200
    assert accepted.json()["page"]["plain_text"] == "Nowy tekst strony."
    assert accepted.json()["page"]["version"] == 3
    undone = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/undo",
        headers=csrf_headers(client),
    )
    assert undone.status_code == 200
    assert undone.json()["page"]["plain_text"] == "Stary tekst"
    assert undone.json()["proposal"]["status"] == "undone"


def test_snapshot_model_is_priced_and_counts_toward_the_cap(client: TestClient) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text=json.dumps({"title": "Po zmianie", "text": "Nowy tekst strony."}),
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini-2024-07-18",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    assert estimate_cost_micros("gpt-4o-mini-2024-07-18", 11, 7) == 6
    _register(client, "ai-snapshot@example.com")
    _enable(client)
    client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 1},
        headers=csrf_headers(client),
    )
    page_id = _page(client, "Snapshot", "Tekst")
    first = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    assert _wait(client, first.json()["id"])["status"] == "completed"
    usage = client.get("/api/v1/ai/usage").json()["entries"]
    assert usage[0]["model"] == "gpt-4o-mini-2024-07-18"
    assert usage[0]["cost_micros"] == 6
    blocked = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Znowu"},
        headers=csrf_headers(client),
    )
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "spend_limited"


def test_unpriced_ledger_row_blocks_a_set_cap(client: TestClient) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text=json.dumps({"title": "Po zmianie", "text": "Nowy tekst strony."}),
            input_tokens=11,
            output_tokens=7,
            model="unlisted-model",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    assert estimate_cost_micros("unlisted-model", 11, 7) is None
    _register(client, "ai-unpriced@example.com")
    _enable(client)
    client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 1_000_000},
        headers=csrf_headers(client),
    )
    page_id = _page(client, "Bez ceny", "Tekst")
    first = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    assert _wait(client, first.json()["id"])["status"] == "completed"
    usage = client.get("/api/v1/ai/usage").json()["entries"]
    assert usage[0]["model"] == "unlisted-model"
    assert usage[0]["cost_micros"] is None
    blocked = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Znowu"},
        headers=csrf_headers(client),
    )
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "spend_limited"


def test_retry_stops_at_the_configured_bound(client: TestClient) -> None:
    provider = ScriptedProvider()
    provider.failures.extend(
        [
            ProviderError("provider_unavailable", "chwilowo", retryable=True),
            ProviderError("provider_unavailable", "chwilowo", retryable=True),
            ProviderError("provider_unavailable", "chwilowo", retryable=True),
        ]
    )
    set_provider_factory(lambda: provider)
    _register(client, "ai-retry-bound@example.com")
    _enable(client)
    page_id = _page(client, "Granica", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    finished = _wait(client, started.json()["id"])
    assert finished["status"] == "failed"
    assert provider.calls == 3
    assert client.get("/api/v1/ai/usage").json()["entries"] == []


def test_overlapping_starts_do_not_exceed_a_set_cap(client: TestClient) -> None:
    provider = ScriptedProvider()
    provider.block = True
    set_provider_factory(lambda: provider)
    _register(client, "ai-overlap@example.com")
    _enable(client)
    capped = client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 1},
        headers=csrf_headers(client),
    )
    assert capped.status_code == 200
    page_id = _page(client, "Równolegle", "Tekst")
    results: list[int] = []
    request_ids: list[str] = []

    def start() -> None:
        response = client.post(
            "/api/v1/ai/proposals",
            json={"page_id": page_id, "instruction": "Popraw"},
            headers=csrf_headers(client),
        )
        results.append(response.status_code)
        if response.status_code == 202:
            request_ids.append(response.json()["id"])

    first = threading.Thread(target=start)
    second = threading.Thread(target=start)
    first.start()
    assert provider.entered.wait(2)
    second.start()
    second.join(3)
    provider.hold.set()
    first.join(3)
    assert sorted(results) == [202, 429]
    assert len(request_ids) == 1
    finished = _wait(client, request_ids[0])
    assert finished["status"] == "completed"
    assert len(client.get("/api/v1/ai/usage").json()["entries"]) == 1
    again = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    assert again.status_code == 429
    assert again.json()["code"] == "spend_limited"


def test_accept_keeps_formula_and_code_blocks(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-formula@example.com")
    _enable(client)
    target = client.post("/api/v1/pages", json={"title": "Cel"}, headers=csrf_headers(client))
    target_id = target.json()["id"]
    created = client.post("/api/v1/pages", json={"title": "Wzór"}, headers=csrf_headers(client))
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": "Wzór",
            "base_version": 1,
            "idempotency_key": f"formula-{page_id}",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": "Pole"}],
                    },
                    {"type": "blockMath", "attrs": {"latex": "E=mc^2"}},
                    {
                        "type": "codeBlock",
                        "attrs": {"language": "python"},
                        "content": [{"type": "text", "text": "print(1)"}],
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "pageLink",
                                "attrs": {"pageId": target_id, "label": "Cel"},
                            }
                        ],
                    },
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200, accepted.text
    page = accepted.json()["page"]
    assert page["plain_text"].startswith("Nowy tekst strony.")
    types = [node["type"] for node in page["content"]["content"]]
    assert "blockMath" in types
    assert "codeBlock" in types
    kept = json.dumps(page["content"])
    assert "E=mc^2" in kept
    assert "print(1)" in kept
    assert target_id in kept


def test_accept_does_not_duplicate_blocks_when_proposal_keeps_their_text(
    client: TestClient,
) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text=json.dumps(
                {
                    "title": "Po zmianie",
                    "text": "Nowy tekst strony.\nWzór x^2 działa\nE=mc^2\nprint(1)\nCel podróży",
                }
            ),
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    _register(client, "ai-no-duplicates@example.com")
    _enable(client)
    target = client.post("/api/v1/pages", json={"title": "Cel"}, headers=csrf_headers(client))
    target_id = target.json()["id"]
    created = client.post("/api/v1/pages", json={"title": "Mieszany"}, headers=csrf_headers(client))
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": "Mieszany",
            "base_version": 1,
            "idempotency_key": f"mixed-{page_id}",
            "content": {
                "type": "doc",
                "content": [
                    {"type": "paragraph", "content": [{"type": "text", "text": "Pole"}]},
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": "Wzór "},
                            {"type": "inlineMath", "attrs": {"latex": "x^2"}},
                            {"type": "text", "text": " działa"},
                        ],
                    },
                    {"type": "blockMath", "attrs": {"latex": "E=mc^2"}},
                    {
                        "type": "codeBlock",
                        "attrs": {"language": "python"},
                        "content": [{"type": "text", "text": "print(1)"}],
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "pageLink",
                                "attrs": {"pageId": target_id, "label": "Cel podróży"},
                            }
                        ],
                    },
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200, accepted.text
    page = accepted.json()["page"]
    blocks = page["content"]["content"]
    assert [node["type"] for node in blocks] == [
        "paragraph",
        "paragraph",
        "blockMath",
        "codeBlock",
        "paragraph",
    ]
    assert blocks[0]["content"] == [{"type": "text", "text": "Nowy tekst strony."}]
    assert [child["type"] for child in blocks[1]["content"]] == ["text", "inlineMath", "text"]
    assert blocks[1]["content"][1]["attrs"]["latex"] == "x^2"
    assert blocks[2]["attrs"]["latex"] == "E=mc^2"
    assert blocks[3]["content"][0]["text"] == "print(1)"
    link = blocks[4]["content"][0]
    assert link["type"] == "pageLink"
    assert link["attrs"]["pageId"] == target_id
    plain = page["plain_text"]
    assert plain.count("E=mc^2") == 1
    assert plain.count("print(1)") == 1
    assert plain.count("x^2") == 1
    assert plain.count("Cel podróży") == 1
    kept = json.dumps(page["content"])
    assert kept.count(target_id) == 1


def test_accept_does_not_leave_an_old_heading_next_to_new_text(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-heading@example.com")
    _enable(client)
    created = client.post("/api/v1/pages", json={"title": "Nagłówek"}, headers=csrf_headers(client))
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": "Nagłówek",
            "base_version": 1,
            "idempotency_key": f"heading-{page_id}",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "heading",
                        "attrs": {"level": 2},
                        "content": [{"type": "text", "text": "Stary nagłówek"}],
                    },
                    {"type": "paragraph", "content": [{"type": "text", "text": "Stary akapit"}]},
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Przepisz"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200, accepted.text
    page = accepted.json()["page"]
    assert [node["type"] for node in page["content"]["content"]] == ["paragraph"]
    assert page["plain_text"] == "Nowy tekst strony."
    assert "Stary nagłówek" not in json.dumps(page["content"])


def test_accept_reuses_unchanged_bold_paragraph_and_heading(client: TestClient) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text=json.dumps(
                {
                    "title": "Plan nauki",
                    "text": "Plan nauki\nWażny fragment.\nNowa wersja.",
                }
            ),
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    _register(client, "ai-bold@example.com")
    _enable(client)
    created = client.post(
        "/api/v1/pages", json={"title": "Pogrubienie"}, headers=csrf_headers(client)
    )
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": "Pogrubienie",
            "base_version": 1,
            "idempotency_key": f"bold-{page_id}",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "heading",
                        "attrs": {"level": 2},
                        "content": [{"type": "text", "text": "Plan nauki"}],
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": "Ważny", "marks": [{"type": "bold"}]},
                            {"type": "text", "text": " fragment."},
                        ],
                    },
                    {"type": "paragraph", "content": [{"type": "text", "text": "Do zmiany."}]},
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200, accepted.text
    page = accepted.json()["page"]
    blocks = page["content"]["content"]
    assert [node["type"] for node in blocks] == ["heading", "paragraph", "paragraph"]
    assert blocks[0]["content"][0]["text"] == "Plan nauki"
    assert blocks[1]["content"][0]["marks"] == [{"type": "bold"}]
    assert blocks[2]["content"][0]["text"] == "Nowa wersja."
    assert page["plain_text"].count("Plan nauki") == 1
    assert page["plain_text"] == "Plan nauki Ważny fragment. Nowa wersja."


def test_retry_then_success_records_one_ledger_row(client: TestClient) -> None:
    provider = ScriptedProvider()
    provider.failures.append(ProviderError("provider_unavailable", "chwilowo", retryable=True))
    set_provider_factory(lambda: provider)
    _register(client, "ai-retry@example.com")
    _enable(client)
    page_id = _page(client, "Retry", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    finished = _wait(client, started.json()["id"])
    assert finished["status"] == "completed"
    assert provider.calls == 2
    usage = client.get("/api/v1/ai/usage").json()["entries"]
    assert len(usage) == 1


def test_timeout_writes_no_proposal(client: TestClient) -> None:
    provider = ScriptedProvider()
    provider.block = True
    set_provider_factory(lambda: provider)
    _register(client, "ai-timeout@example.com")
    _enable(client)
    page_id = _page(client, "Czas", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    finished = _wait(client, started.json()["id"])
    assert finished["status"] == "timeout"
    assert finished["proposal"] is None
    assert client.get("/api/v1/ai/usage").json()["entries"] == []


def test_cancel_stops_a_running_request(client: TestClient) -> None:
    provider = ScriptedProvider()
    provider.block = True
    set_provider_factory(lambda: provider)
    _register(client, "ai-cancel@example.com")
    _enable(client)
    page_id = _page(client, "Anuluj", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    assert provider.entered.wait(2)
    cancelled = client.post(
        f"/api/v1/ai/requests/{started.json()['id']}/cancel",
        headers=csrf_headers(client),
    )
    assert cancelled.status_code == 200
    finished = _wait(client, started.json()["id"])
    assert finished["status"] == "cancelled"
    assert client.get(f"/api/v1/pages/{page_id}").json()["plain_text"] == "Tekst"


def test_rate_limit_blocks_without_a_ledger_row(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-rate@example.com")
    _enable(client)
    page_id = _page(client, "Limit", "Tekst")
    for index in range(10):
        started = client.post(
            "/api/v1/ai/proposals",
            json={"page_id": page_id, "instruction": f"Popraw {index}"},
            headers=csrf_headers(client),
        )
        assert started.status_code == 202
        assert _wait(client, started.json()["id"])["status"] == "completed"
    blocked = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Jeszcze raz"},
        headers=csrf_headers(client),
    )
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "rate_limited"
    assert len(client.get("/api/v1/ai/usage").json()["entries"]) == 10


def test_spend_cap_blocks_after_recorded_cost(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-spend@example.com")
    _enable(client)
    blank = client.get("/api/v1/ai/settings")
    assert blank.json()["monthly_cap_micros"] is None
    capped = client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 1},
        headers=csrf_headers(client),
    )
    assert capped.status_code == 200
    page_id = _page(client, "Budżet", "Tekst")
    first = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    assert _wait(client, first.json()["id"])["status"] == "completed"
    blocked = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Znowu"},
        headers=csrf_headers(client),
    )
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "spend_limited"
    assert len(client.get("/api/v1/ai/usage").json()["entries"]) == 1


def test_other_user_cannot_read_request_or_proposal(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-idor-a@example.com")
    _enable(client)
    page_id = _page(client, "Prywatna", "Sekret A")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    finished = _wait(client, started.json()["id"])
    proposal = finished["proposal"]
    assert isinstance(proposal, dict)
    _register(client, "ai-idor-b@example.com")
    hidden = client.get(f"/api/v1/ai/requests/{started.json()['id']}")
    assert hidden.status_code == 404
    assert "Sekret A" not in hidden.text
    proposal_hidden = client.get(f"/api/v1/ai/proposals/{proposal['id']}")
    assert proposal_hidden.status_code == 404
    assert client.get("/api/v1/ai/usage").json()["entries"] == []
    request_id = started.json()["id"]
    proposal_id = proposal["id"]
    for path in (
        f"/api/v1/ai/requests/{request_id}/cancel",
        f"/api/v1/ai/proposals/{proposal_id}/accept",
        f"/api/v1/ai/proposals/{proposal_id}/reject",
        f"/api/v1/ai/proposals/{proposal_id}/undo",
    ):
        denied = client.post(path, headers=csrf_headers(client))
        assert denied.status_code == 404
        assert "Sekret A" not in denied.text


def _me_id(client: TestClient) -> str:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 200
    return str(response.json()["id"])


def _insert_running_request(client: TestClient, page_id: str) -> str:
    db = session_factory()()
    try:
        row = AIRequest(
            user_id=uuid.UUID(_me_id(client)),
            page_id=uuid.UUID(page_id),
            provider="openai",
            model="gpt-4o-mini",
            status="running",
        )
        db.add(row)
        db.commit()
        return str(row.id)
    finally:
        db.close()


def test_orphaned_running_request_is_reconciled_and_stops_blocking(
    client: TestClient,
) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-orphan@example.com")
    _enable(client)
    capped = client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 1_000_000},
        headers=csrf_headers(client),
    )
    assert capped.status_code == 200
    page_id = _page(client, "Osierocone", "Tekst")
    orphan_id = _insert_running_request(client, page_id)
    viewed = client.get(f"/api/v1/ai/requests/{orphan_id}")
    assert viewed.status_code == 200
    assert viewed.json()["status"] == "failed"
    assert viewed.json()["error_code"] == "interrupted"
    cancelled = client.post(
        f"/api/v1/ai/requests/{orphan_id}/cancel",
        headers=csrf_headers(client),
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "failed"
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    assert started.status_code == 202
    assert _wait(client, started.json()["id"])["status"] == "completed"


def test_run_proposal_without_key_fails_instead_of_staying_running(
    client: TestClient,
) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-nokey@example.com")
    page_id = _page(client, "Bez klucza", "Tekst")
    request_id = _insert_running_request(client, page_id)
    _run_proposal(
        uuid.UUID(request_id),
        uuid.UUID(_me_id(client)),
        uuid.UUID(page_id),
        1,
        "Bez klucza",
        "Tekst",
        {"type": "doc", "content": [{"type": "paragraph"}]},
        "Popraw",
    )
    viewed = client.get(f"/api/v1/ai/requests/{request_id}")
    assert viewed.json()["status"] == "failed"
    assert viewed.json()["error_code"] == "key_required"
    assert provider.calls == 0


def test_bad_provider_response_records_usage(client: TestClient) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text="to nie jest json",
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    _register(client, "ai-badjson@example.com")
    _enable(client)
    page_id = _page(client, "Zła odpowiedź", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    finished = _wait(client, started.json()["id"])
    assert finished["status"] == "failed"
    assert finished["error_code"] == "provider_bad_response"
    assert finished["proposal"] is None
    assert finished["input_tokens"] == 11
    assert finished["output_tokens"] == 7
    usage = client.get("/api/v1/ai/usage").json()["entries"]
    assert len(usage) == 1
    assert usage[0]["cost_micros"] == 6


def test_cancel_after_provider_result_still_records_usage(
    client: TestClient,
) -> None:
    provider = ScriptedProvider()
    release = threading.Event()

    def handler(user: str) -> ProviderResult:
        release.wait(5)
        return ProviderResult(
            text=json.dumps({"title": "Po zmianie", "text": "Nowy tekst."}),
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    _register(client, "ai-latecancel@example.com")
    _enable(client)
    page_id = _page(client, "Późne anulowanie", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    request_id = started.json()["id"]
    assert provider.entered.wait(2)
    provider.after_result = lambda: request_cancel(uuid.UUID(request_id))
    release.set()
    finished = _wait(client, request_id)
    assert finished["status"] == "cancelled"
    assert finished["proposal"] is None
    assert finished["input_tokens"] == 11
    assert finished["output_tokens"] == 7
    usage = client.get("/api/v1/ai/usage").json()["entries"]
    assert len(usage) == 1
    assert usage[0]["cost_micros"] == 6


def test_monthly_cap_accepts_values_above_int32(client: TestClient) -> None:
    _register(client, "ai-bigcap@example.com")
    _enable(client)
    ok = client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 3_000_000_000},
        headers=csrf_headers(client),
    )
    assert ok.status_code == 200
    assert ok.json()["monthly_cap_micros"] == 3_000_000_000
    over = client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": 2_000_000_000_000},
        headers=csrf_headers(client),
    )
    assert over.status_code == 422
    assert over.json()["code"] == "validation_error"
    negative = client.put(
        "/api/v1/ai/settings",
        json={"monthly_cap_micros": -1},
        headers=csrf_headers(client),
    )
    assert negative.status_code == 422


def test_list_proposals_for_page(client: TestClient) -> None:
    provider = ScriptedProvider()
    set_provider_factory(lambda: provider)
    _register(client, "ai-list@example.com")
    _enable(client)
    page_id = _page(client, "Lista", "Tekst")
    other_id = _page(client, "Inna", "Tekst")
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    listed = client.get(f"/api/v1/ai/proposals?page_id={page_id}")
    assert listed.status_code == 200
    proposals = listed.json()["proposals"]
    assert len(proposals) == 1
    assert proposals[0]["id"] == proposal["id"]
    assert proposals[0]["status"] == "pending"
    empty = client.get(f"/api/v1/ai/proposals?page_id={other_id}")
    assert empty.status_code == 200
    assert empty.json()["proposals"] == []
    _register(client, "ai-list-other@example.com")
    denied = client.get(f"/api/v1/ai/proposals?page_id={page_id}")
    assert denied.status_code == 404


def test_price_key_matches_only_dated_snapshots() -> None:
    assert price_key("gpt-4o-mini") == "gpt-4o-mini"
    assert price_key("gpt-4o-mini-2024-07-18") == "gpt-4o-mini"
    assert price_key("gpt-4o-mini-tts") is None
    assert price_key("gpt-4o-mini-audio") is None
    assert price_key("gpt-4o-mini-transcribe") is None
    assert price_key("unlisted-model") is None
    assert estimate_cost_micros("gpt-4o-mini", 3, 0) == 1


def test_accept_keeps_lists_quotes_and_rules(client: TestClient) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text=json.dumps(
                {"title": "Po zmianie", "text": "Nowy tekst\nPierwszy element\nCytat fragment"}
            ),
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    _register(client, "ai-containers@example.com")
    _enable(client)
    created = client.post("/api/v1/pages", json={"title": "Listy"}, headers=csrf_headers(client))
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": "Listy",
            "base_version": 1,
            "idempotency_key": f"containers-{page_id}",
            "content": {
                "type": "doc",
                "content": [
                    {"type": "paragraph", "content": [{"type": "text", "text": "Stary wstęp"}]},
                    {
                        "type": "bulletList",
                        "content": [
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "content": [{"type": "text", "text": "Pierwszy element"}],
                                    }
                                ],
                            }
                        ],
                    },
                    {
                        "type": "blockquote",
                        "content": [
                            {
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Cytat fragment"}],
                            }
                        ],
                    },
                    {"type": "horizontalRule"},
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200, accepted.text
    page = accepted.json()["page"]
    types = [node["type"] for node in page["content"]["content"]]
    assert "bulletList" in types
    assert "blockquote" in types
    assert "horizontalRule" in types
    assert types.index("bulletList") < types.index("blockquote")
    kept = json.dumps(page["content"])
    assert "Pierwszy element" in kept
    assert "Cytat fragment" in kept


def test_accept_reuses_blocks_with_inline_atoms(client: TestClient) -> None:
    provider = ScriptedProvider()

    def handler(user: str) -> ProviderResult:
        return ProviderResult(
            text=json.dumps({"title": "Po zmianie", "text": "Wzór x^2 działa\nWażny z^3 fragment"}),
            input_tokens=11,
            output_tokens=7,
            model="gpt-4o-mini",
        )

    provider.handler = handler
    set_provider_factory(lambda: provider)
    _register(client, "ai-atomblocks@example.com")
    _enable(client)
    created = client.post("/api/v1/pages", json={"title": "Atomy"}, headers=csrf_headers(client))
    page_id = created.json()["id"]
    saved = client.put(
        f"/api/v1/pages/{page_id}",
        json={
            "title": "Atomy",
            "base_version": 1,
            "idempotency_key": f"atomb{page_id}",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "heading",
                        "attrs": {"level": 2},
                        "content": [
                            {"type": "text", "text": "Wzór "},
                            {"type": "inlineMath", "attrs": {"latex": "x^2"}},
                            {"type": "text", "text": " działa"},
                        ],
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": "Ważny ", "marks": [{"type": "bold"}]},
                            {"type": "inlineMath", "attrs": {"latex": "z^3"}},
                            {"type": "text", "text": " fragment"},
                        ],
                    },
                ],
            },
        },
        headers=csrf_headers(client),
    )
    assert saved.status_code == 200, saved.text
    started = client.post(
        "/api/v1/ai/proposals",
        json={"page_id": page_id, "instruction": "Popraw"},
        headers=csrf_headers(client),
    )
    proposal = _wait(client, started.json()["id"])["proposal"]
    assert isinstance(proposal, dict)
    accepted = client.post(
        f"/api/v1/ai/proposals/{proposal['id']}/accept",
        headers=csrf_headers(client),
    )
    assert accepted.status_code == 200, accepted.text
    page = accepted.json()["page"]
    blocks = page["content"]["content"]
    assert [node["type"] for node in blocks] == ["heading", "paragraph"]
    assert blocks[0]["attrs"]["level"] == 2
    assert blocks[1]["content"][0]["marks"] == [{"type": "bold"}]
    kept = json.dumps(page["content"])
    assert kept.count("x^2") == 1
    assert kept.count("z^3") == 1
