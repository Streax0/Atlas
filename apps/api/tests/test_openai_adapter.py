import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from atlas_api.ai.openai_adapter import OpenAIProvider
from atlas_api.ai.provider import ProviderError
from atlas_api.config import get_settings


def _serve(handler: type[BaseHTTPRequestHandler]) -> tuple[ThreadingHTTPServer, int]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, int(server.server_address[1])


def test_openai_adapter_reads_usage_from_provider_response(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length))
            assert self.path.endswith("/chat/completions")
            assert self.headers["Authorization"] == "Bearer local-test-key"
            assert body["model"] == "gpt-4o-mini"
            payload = json.dumps(
                {
                    "model": "gpt-4o-mini-2024-07-18",
                    "choices": [{"message": {"content": '{"title":"A","text":"B"}'}}],
                    "usage": {"prompt_tokens": 4, "completion_tokens": 6},
                }
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format: str, *args: object) -> None:
            return

    server, port = _serve(Handler)
    monkeypatch.setenv("ATLAS_OPENAI_BASE_URL", f"http://127.0.0.1:{port}/v1")
    get_settings.cache_clear()
    try:
        result = OpenAIProvider().complete(
            api_key="local-test-key",
            model="gpt-4o-mini",
            system="system",
            user="user",
            timeout=2,
            cancelled=lambda: False,
        )
    finally:
        server.shutdown()
        get_settings.cache_clear()
    assert result.input_tokens == 4
    assert result.output_tokens == 6
    assert result.model == "gpt-4o-mini-2024-07-18"
    assert OpenAIProvider.capabilities.embeddings is False


def test_openai_adapter_maps_auth_failure(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            self.send_response(401)
            self.end_headers()

        def log_message(self, format: str, *args: object) -> None:
            return

    server, port = _serve(Handler)
    monkeypatch.setenv("ATLAS_OPENAI_BASE_URL", f"http://127.0.0.1:{port}/v1")
    get_settings.cache_clear()
    try:
        OpenAIProvider().complete(
            api_key="local-test-key",
            model="gpt-4o-mini",
            system="system",
            user="user",
            timeout=2,
            cancelled=lambda: False,
        )
    except ProviderError as exc:
        assert exc.code == "provider_auth"
        assert exc.retryable is False
    else:
        raise AssertionError("expected provider error")
    finally:
        server.shutdown()
        get_settings.cache_clear()


def test_openai_adapter_cancel_closes_an_in_flight_call(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    started = threading.Event()
    release = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            started.set()
            release.wait(5)
            self.send_response(200)
            self.end_headers()

        def log_message(self, format: str, *args: object) -> None:
            return

    server, port = _serve(Handler)
    monkeypatch.setenv("ATLAS_OPENAI_BASE_URL", f"http://127.0.0.1:{port}/v1")
    get_settings.cache_clear()
    cancelled = threading.Event()
    outcome: list[str] = []

    def run() -> None:
        try:
            OpenAIProvider().complete(
                api_key="local-test-key",
                model="gpt-4o-mini",
                system="system",
                user="user",
                timeout=5,
                cancelled=cancelled.is_set,
            )
        except ProviderError as exc:
            outcome.append(exc.code)
        else:
            outcome.append("completed")

    worker = threading.Thread(target=run)
    worker.start()
    try:
        assert started.wait(2)
        cancelled.set()
        worker.join(2)
        assert not worker.is_alive()
        assert outcome == ["cancelled"]
    finally:
        release.set()
        server.shutdown()
        get_settings.cache_clear()
