from collections.abc import Iterator

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from atlas_api.db import get_session
from atlas_api.models import SessionRecord, User
from atlas_api.security import (
    CSRF_COOKIE,
    CSRF_HEADER,
    SESSION_COOKIE,
    consume_csrf_challenge,
    load_session,
    tokens_match,
)


def db_session() -> Iterator[Session]:
    yield from get_session()


def require_csrf(request: Request, db: Session = Depends(db_session)) -> None:
    header = request.headers.get(CSRF_HEADER)
    cookie = request.cookies.get(CSRF_COOKIE)
    if not header or not cookie or header != cookie:
        raise HTTPException(
            status_code=403,
            detail={"code": "csrf_rejected", "message": "Brak ważnego tokenu CSRF."},
        )
    session = load_session(db, request.cookies.get(SESSION_COOKIE))
    request.state.session = session
    if session is not None:
        if not tokens_match(header, session.csrf_hash):
            raise HTTPException(
                status_code=403,
                detail={"code": "csrf_rejected", "message": "Brak ważnego tokenu CSRF."},
            )
        return
    if not consume_csrf_challenge(db, header):
        db.commit()
        raise HTTPException(
            status_code=403,
            detail={"code": "csrf_rejected", "message": "Brak ważnego tokenu CSRF."},
        )
    db.commit()


def load_request_session(
    request: Request, db: Session = Depends(db_session)
) -> SessionRecord | None:
    record = load_session(db, request.cookies.get(SESSION_COOKIE))
    request.state.session = record
    return record


def require_user(
    request: Request,
    db: Session = Depends(db_session),
    session: SessionRecord | None = Depends(load_request_session),
) -> User:
    if session is None:
        raise HTTPException(
            status_code=401,
            detail={"code": "unauthenticated", "message": "Zaloguj się, aby kontynuować."},
        )
    user = db.get(User, session.user_id)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail={"code": "unauthenticated", "message": "Zaloguj się, aby kontynuować."},
        )
    request.state.user = user
    return user
