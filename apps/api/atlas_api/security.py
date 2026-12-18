import hashlib
import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from atlas_api.config import get_settings
from atlas_api.models import CsrfChallenge, LoginThrottle, SessionRecord, User

password_hasher = PasswordHash.recommended()

SESSION_COOKIE = "atlas_session"
CSRF_COOKIE = "atlas_csrf"
CSRF_HEADER = "X-CSRF-Token"


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def tokens_match(token: str, token_hash: str) -> bool:
    return hmac.compare_digest(hash_token(token), token_hash)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def session_expiry() -> datetime:
    return datetime.now(UTC) + timedelta(hours=get_settings().session_ttl_hours)


def revoke_user_sessions(db: Session, user_id: uuid.UUID) -> None:
    rows = db.scalars(select(SessionRecord).where(SessionRecord.user_id == user_id)).all()
    for row in rows:
        db.delete(row)
    db.flush()


def store_csrf_challenge(db: Session, token: str) -> None:
    db.add(
        CsrfChallenge(
            token_hash=hash_token(token),
            expires_at=datetime.now(UTC) + timedelta(hours=2),
        )
    )
    db.flush()


def consume_csrf_challenge(db: Session, token: str) -> bool:
    record = db.scalar(select(CsrfChallenge).where(CsrfChallenge.token_hash == hash_token(token)))
    if record is None:
        return False
    expires = record.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=UTC)
    db.delete(record)
    db.flush()
    return expires > datetime.now(UTC)


def create_session(db: Session, user: User) -> tuple[str, str, SessionRecord]:
    raw = new_token()
    csrf = new_token()
    record = SessionRecord(
        user_id=user.id,
        token_hash=hash_token(raw),
        csrf_hash=hash_token(csrf),
        expires_at=session_expiry(),
    )
    db.add(record)
    db.flush()
    return raw, csrf, record


def load_session(db: Session, raw_token: str | None) -> SessionRecord | None:
    if not raw_token:
        return None
    record = db.scalar(
        select(SessionRecord).where(SessionRecord.token_hash == hash_token(raw_token))
    )
    if record is None:
        return None
    expires = record.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=UTC)
    if expires <= datetime.now(UTC):
        db.delete(record)
        db.flush()
        return None
    return record


def client_ip(fallback: str | None) -> str:
    return (fallback or "unknown")[:64]


def throttle_locked(db: Session, email: str, ip: str) -> bool:
    row = db.scalar(
        select(LoginThrottle).where(LoginThrottle.email == email, LoginThrottle.ip == ip)
    )
    if row is None or row.locked_until is None:
        return False
    locked = row.locked_until
    if locked.tzinfo is None:
        locked = locked.replace(tzinfo=UTC)
    return locked > datetime.now(UTC)


def record_login_failure(db: Session, email: str, ip: str) -> None:
    settings = get_settings()
    row = db.scalar(
        select(LoginThrottle).where(LoginThrottle.email == email, LoginThrottle.ip == ip)
    )
    if row is None:
        row = LoginThrottle(email=email, ip=ip, failed_count=0)
        db.add(row)
        db.flush()
    row.failed_count += 1
    if row.failed_count >= settings.login_max_failures:
        row.locked_until = datetime.now(UTC) + timedelta(minutes=settings.login_lock_minutes)
    db.flush()


def reset_login_failures(db: Session, email: str, ip: str) -> None:
    row = db.scalar(
        select(LoginThrottle).where(LoginThrottle.email == email, LoginThrottle.ip == ip)
    )
    if row is not None:
        row.failed_count = 0
        row.locked_until = None
        db.flush()
