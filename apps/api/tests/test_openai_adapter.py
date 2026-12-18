import httpx

from atlas_api.ai.openai_adapter import OpenAIProvider
from atlas_api.ai.provider import ProviderError


def test_openai_adapter_reads_usage_from_provider_response(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    def fake_post(url: str, **kwargs: object) -> httpx.Response:
        assert url.endswith("/chat/completions")
        headers = kwargs["headers"]
        assert isinstance(headers, dict)
        assert headers["Authorization"] == "Bearer local-test-key"
        request = httpx.Request("POST", url)
        return httpx.Response(
            200,
            request=request,
            json={
                "model": "gpt-4o-mini",
                "choices": [{"message": {"content": '{"title":"A","text":"B"}'}}],
                "usage": {"prompt_tokens": 4, "completion_tokens": 6},
            },
        )

    monkeypatch.setattr(httpx, "post", fake_post)
    result = OpenAIProvider().complete(
        api_key="local-test-key",
        model="gpt-4o-mini",
        system="system",
        user="user",
        timeout=2,
        cancelled=lambda: False,
    )
    assert result.input_tokens == 4
    assert result.output_tokens == 6
    assert result.model == "gpt-4o-mini"


def test_openai_adapter_maps_auth_failure(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    def fake_post(url: str, **kwargs: object) -> httpx.Response:
        request = httpx.Request("POST", url)
        return httpx.Response(401, request=request, json={"error": "no"})

    monkeypatch.setattr(httpx, "post", fake_post)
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
