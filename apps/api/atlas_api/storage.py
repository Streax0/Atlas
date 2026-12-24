from __future__ import annotations

from pathlib import Path

from atlas_api.config import get_settings


class StorageError(RuntimeError):
    pass


def _root() -> Path:
    return Path(get_settings().storage_dir).expanduser().resolve()


def _path_for(key: str) -> Path:
    root = _root().resolve()
    candidate = (root / key).resolve()
    if candidate != root and root not in candidate.parents:
        raise StorageError("Nieprawidłowy klucz obiektu.")
    return candidate


def put(key: str, data: bytes) -> None:
    path = _path_for(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def get(key: str) -> bytes:
    path = _path_for(key)
    if not path.is_file():
        raise StorageError("Obiekt nie istnieje.")
    return path.read_bytes()


def delete(key: str) -> None:
    path = _path_for(key)
    if path.is_file():
        path.unlink()


def exists(key: str) -> bool:
    return _path_for(key).is_file()
