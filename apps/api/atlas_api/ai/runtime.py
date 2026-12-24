from __future__ import annotations

import threading
import uuid
from collections.abc import Callable

from atlas_api.ai.openai_adapter import OpenAIProvider
from atlas_api.ai.provider import AIProvider

ProviderFactory = Callable[[], AIProvider]

_factory: ProviderFactory = OpenAIProvider
_cancel: dict[uuid.UUID, threading.Event] = {}
_active: set[uuid.UUID] = set()
_lock = threading.Lock()


def set_provider_factory(factory: ProviderFactory) -> None:
    global _factory
    _factory = factory


def reset_provider_factory() -> None:
    global _factory
    _factory = OpenAIProvider


def current_provider() -> AIProvider:
    return _factory()


def register_cancel(request_id: uuid.UUID) -> threading.Event:
    event = threading.Event()
    with _lock:
        _cancel[request_id] = event
        _active.add(request_id)
    return event


def request_is_active(request_id: uuid.UUID) -> bool:
    with _lock:
        return request_id in _active


def request_cancel(request_id: uuid.UUID) -> None:
    with _lock:
        event = _cancel.get(request_id)
    if event is not None:
        event.set()


def cancel_event(request_id: uuid.UUID) -> threading.Event:
    with _lock:
        event = _cancel.get(request_id)
    if event is None:
        return register_cancel(request_id)
    return event


def clear_cancel(request_id: uuid.UUID) -> None:
    with _lock:
        _cancel.pop(request_id, None)
        _active.discard(request_id)
