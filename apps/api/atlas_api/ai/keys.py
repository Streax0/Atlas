import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from atlas_api.config import get_settings


class KeySecretMissing(Exception):
    pass


def _fernet() -> Fernet:
    secret = get_settings().ai_key_secret
    if not secret:
        raise KeySecretMissing
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_key(raw: str) -> str:
    return _fernet().encrypt(raw.encode("utf-8")).decode("ascii")


def decrypt_key(ciphertext: str) -> str:
    try:
        return _fernet().decrypt(ciphertext.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise KeySecretMissing from exc


def last4(raw: str) -> str:
    cleaned = raw.strip()
    if len(cleaned) < 4:
        return cleaned
    return cleaned[-4:]
