from __future__ import annotations

import httpx

from atlas_api.ai.provider import CancelCheck, ProviderError, ProviderResult
from atlas_api.config import get_settings


class OpenAIProvider:
    name = "openai"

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
        if cancelled():
            raise ProviderError("cancelled", "Żądanie zostało anulowane.", retryable=False)
        url = get_settings().openai_base_url.rstrip("/") + "/chat/completions"
        try:
            response = httpx.post(
                url,
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "temperature": 0,
                },
                timeout=timeout,
            )
        except httpx.TimeoutException as exc:
            raise ProviderError(
                "provider_timeout", "Dostawca nie odpowiedział w limicie czasu.", retryable=True
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderError(
                "provider_unavailable", "Nie udało się połączyć z dostawcą.", retryable=True
            ) from exc
        if cancelled():
            raise ProviderError("cancelled", "Żądanie zostało anulowane.", retryable=False)
        if response.status_code in {401, 403}:
            raise ProviderError(
                "provider_auth", "Klucz dostawcy został odrzucony.", retryable=False
            )
        if response.status_code == 429 or response.status_code >= 500:
            raise ProviderError(
                "provider_unavailable", "Dostawca chwilowo nie odpowiada.", retryable=True
            )
        if response.status_code >= 400:
            raise ProviderError("provider_rejected", "Dostawca odrzucił żądanie.", retryable=False)
        body = response.json()
        try:
            text = body["choices"][0]["message"]["content"]
            usage = body["usage"]
            input_tokens = int(usage["prompt_tokens"])
            output_tokens = int(usage["completion_tokens"])
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ProviderError(
                "provider_bad_response", "Odpowiedź dostawcy jest niekompletna.", retryable=False
            ) from exc
        if not isinstance(text, str):
            raise ProviderError(
                "provider_bad_response", "Odpowiedź dostawcy jest niekompletna.", retryable=False
            )
        returned_model = body.get("model")
        return ProviderResult(
            text=text,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            model=returned_model if isinstance(returned_model, str) else model,
        )
