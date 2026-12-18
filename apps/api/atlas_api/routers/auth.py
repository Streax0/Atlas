from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from atlas_api.cookies import clear_session_cookies, set_csrf_cookie, set_session_cookies
from atlas_api.deps import db_session, load_request_session, require_csrf, require_user
from atlas_api.models import AuditEvent, SessionRecord, User, Workspace
from atlas_api.schemas import CsrfOut, LoginRequest, RegisterRequest, UserOut
from atlas_api.security import (
    client_ip,
    create_session,
    hash_password,
    hash_token,
    new_token,
    normalize_email,
    record_login_failure,
    reset_login_failures,
    revoke_user_sessions,
    store_csrf_challenge,
    throttle_locked,
    verify_password,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

GENERIC_LOGIN = "Nieprawidłowy e-mail lub hasło."


def _audit(db: Session, request: Request, action: str, user_id: UUID | None = None) -> None:
    db.add(
        AuditEvent(
            user_id=user_id,
            action=action,
            request_id=getattr(request.state, "request_id", "missing"),
        )
    )


@router.get("/csrf", response_model=CsrfOut)
def issue_csrf(
    response: Response,
    db: Session = Depends(db_session),
    session: SessionRecord | None = Depends(load_request_session),
) -> CsrfOut:
    token = new_token()
    store_csrf_challenge(db, token)
    if session is not None:
        session.csrf_hash = hash_token(token)
    db.commit()
    set_csrf_cookie(response, token)
    return CsrfOut(csrf_token=token)


@router.post("/register", response_model=UserOut, status_code=201)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(db_session),
    _: None = Depends(require_csrf),
) -> UserOut:
    email = normalize_email(str(payload.email))
    existing = db.scalar(select(User).where(User.email == email))
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "email_taken",
                "message": "Konto z tym adresem już istnieje.",
                "fields": {"email": "Ten adres e-mail jest już zajęty."},
            },
        )
    user = User(email=email, password_hash=hash_password(payload.password))
    db.add(user)
    db.flush()
    db.add(Workspace(user_id=user.id, name="Obszar roboczy"))
    raw, csrf, _session = create_session(db, user)
    _audit(db, request, "register", user.id)
    db.commit()
    set_session_cookies(response, raw, csrf)
    return UserOut(id=user.id, email=user.email)


@router.post("/login", response_model=UserOut)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(db_session),
    _: None = Depends(require_csrf),
) -> UserOut:
    email = normalize_email(str(payload.email))
    # Stage 1 binds throttle to the direct client address. A caller-supplied
    # X-Forwarded-For value is ignored so it cannot reset the failure counter.
    ip = client_ip(request.client.host if request.client else None)
    if throttle_locked(db, email, ip):
        raise HTTPException(
            status_code=429,
            detail={
                "code": "login_throttled",
                "message": "Zbyt wiele nieudanych prób. Spróbuj później.",
            },
        )
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(payload.password, user.password_hash):
        record_login_failure(db, email, ip)
        _audit(db, request, "login_failed", user.id if user else None)
        db.commit()
        raise HTTPException(
            status_code=401, detail={"code": "invalid_credentials", "message": GENERIC_LOGIN}
        )
    reset_login_failures(db, email, ip)
    revoke_user_sessions(db, user.id)
    raw, csrf, _session = create_session(db, user)
    _audit(db, request, "login", user.id)
    db.commit()
    set_session_cookies(response, raw, csrf)
    return UserOut(id=user.id, email=user.email)


@router.post("/logout", status_code=204)
def logout(
    request: Request,
    db: Session = Depends(db_session),
    session: SessionRecord | None = Depends(load_request_session),
    _: None = Depends(require_csrf),
) -> Response:
    response = Response(status_code=204)
    if session is not None:
        _audit(db, request, "logout", session.user_id)
        db.delete(session)
        db.commit()
    clear_session_cookies(response)
    return response


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(require_user)) -> UserOut:
    return UserOut(id=user.id, email=user.email)
