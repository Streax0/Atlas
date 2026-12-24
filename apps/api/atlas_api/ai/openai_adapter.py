from __future__ import annotations

import http.client
import json
import os
import socket
import threading
from urllib.parse import urlparse

from atlas_api.ai.provider import CancelCheck, ProviderCapabilities, ProviderError, ProviderResult
from atlas_api.config import get_settings


class OpenAIProvider:
    name = "openai"
    capabilities = ProviderCapabilities(streaming=False, structured_output=False, embeddings=False)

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
        parsed = urlparse(get_settings().openai_base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ProviderError(
                "provider_unavailable", "Nie udało się połączyć z dostawcą.", retryable=True
            )
        path = parsed.path.rstrip("/") + "/chat/completions"
        payload = json.dumps(
            {
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0,
            }
        )
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        if parsed.scheme == "https":
            connection: http.client.HTTPConnection = http.client.HTTPSConnection(
                parsed.hostname, parsed.port, timeout=timeout
            )
        else:
            connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=timeout)
        finished = threading.Event()
        holder: dict[str, socket.socket | None] = {"sock": None}

        def watch_cancel() -> None:
            while not finished.wait(0.05):
                if not cancelled():
                    continue
                sock = holder["sock"]
                if sock is None:
                    continue
                if os.name == "nt":
                    # Windows: shutdown()/close() do not wake a recv() blocked
                    # in another thread while a makefile() reference is open.
                    # Force-closesocket interrupts it; detach() keeps Python
                    # from closing the same handle a second time.
                    try:
                        import ctypes

                        handle = sock.fileno()
                        ctypes.WinDLL("ws2_32").closesocket(handle)
                        sock.detach()
                    except (OSError, ValueError):
                        pass
                else:
                    try:
                        sock.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                    try:
                        sock.close()
                    except OSError:
                        pass
                return

        watcher = threading.Thread(target=watch_cancel, daemon=True)
        watcher.start()
        try:
            connection.connect()
            holder["sock"] = connection.sock
            if cancelled():
                raise ProviderError("cancelled", "Żądanie zostało anulowane.", retryable=False)
            connection.request("POST", path, body=payload, headers=headers)
            response = connection.getresponse()
            raw = response.read()
            status = response.status
        except TimeoutError as exc:
            raise ProviderError(
                "provider_timeout", "Dostawca nie odpowiedział w limicie czasu.", retryable=True
            ) from exc
        except (OSError, http.client.HTTPException) as exc:
            if cancelled():
                raise ProviderError(
                    "cancelled", "Żądanie zostało anulowane.", retryable=False
                ) from exc
            raise ProviderError(
                "provider_unavailable", "Nie udało się połączyć z dostawcą.", retryable=True
            ) from exc
        finally:
            finished.set()
            try:
                connection.close()
            except OSError:
                pass
        if cancelled():
            raise ProviderError("cancelled", "Żądanie zostało anulowane.", retryable=False)
        if status in {401, 403}:
            raise ProviderError(
                "provider_auth", "Klucz dostawcy został odrzucony.", retryable=False
            )
        if status == 429 or status >= 500:
            raise ProviderError(
                "provider_unavailable", "Dostawca chwilowo nie odpowiada.", retryable=True
            )
        if status >= 400:
            raise ProviderError("provider_rejected", "Dostawca odrzucił żądanie.", retryable=False)
        try:
            body = json.loads(raw.decode())
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError(
                "provider_bad_response", "Odpowiedź dostawcy jest niekompletna.", retryable=False
            ) from exc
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
