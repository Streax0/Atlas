from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

CancelCheck = Callable[[], bool]


@dataclass(frozen=True)
class ProviderCapabilities:
    streaming: bool
    structured_output: bool
    embeddings: bool


@dataclass(frozen=True)
class ProviderResult:
    text: str
    input_tokens: int
    output_tokens: int
    model: str


class ProviderError(Exception):
    def __init__(self, code: str, message: str, *, retryable: bool) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable


class AIProvider(Protocol):
    name: str
    capabilities: ProviderCapabilities

    def complete(
        self,
        *,
        api_key: str,
        model: str,
        system: str,
        user: str,
        timeout: float,
        cancelled: CancelCheck,
    ) -> ProviderResult: ...


PRICE_TABLE_VERSION = "2026-12-18"
# Microdollars per token, from the public gpt-4o-mini list used for the ledger estimate.
_PRICE_MICROS_PER_TOKEN = {
    "gpt-4o-mini": (150_000, 600_000),
}


_SNAPSHOT_RE = re.compile(r"gpt-4o-mini-\d{4}-\d{2}-\d{2}")


def price_key(model: str) -> str | None:
    if model in _PRICE_MICROS_PER_TOKEN:
        return model
    # OpenAI returns a dated snapshot for the gpt-4o-mini alias; other
    # suffixed models (tts, audio, transcribe) have different pricing.
    if _SNAPSHOT_RE.fullmatch(model):
        return "gpt-4o-mini"
    return None


def estimate_cost_micros(model: str, input_tokens: int, output_tokens: int) -> int | None:
    key = price_key(model)
    if key is None:
        return None
    prices = _PRICE_MICROS_PER_TOKEN[key]
    input_price, output_price = prices
    micros = input_tokens * input_price + output_tokens * output_price
    return -(-micros // 1_000_000)
