from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

CancelCheck = Callable[[], bool]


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


def estimate_cost_micros(model: str, input_tokens: int, output_tokens: int) -> int | None:
    prices = _PRICE_MICROS_PER_TOKEN.get(model)
    if prices is None:
        return None
    input_price, output_price = prices
    return (input_tokens * input_price + output_tokens * output_price) // 1_000_000
