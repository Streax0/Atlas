from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from atlas_api.ai.service import (
    accept_proposal,
    cancel_request,
    config_for,
    list_proposals,
    proposal_out,
    reconcile_running,
    reject_proposal,
    save_settings,
    settings_out,
    start_proposal,
    undo_proposal,
)
from atlas_api.deps import db_session, require_csrf, require_user
from atlas_api.models import AIProposal, AIRequest, UsageLedger, User

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


class SettingsUpdate(BaseModel):
    consent_granted: bool | None = None
    api_key: str | None = Field(default=None, max_length=256)
    clear_key: bool = False
    monthly_cap_micros: int | None = Field(default=None, ge=0, le=1_000_000_000_000)


class ProposalCreate(BaseModel):
    page_id: uuid.UUID
    instruction: str = Field(min_length=1, max_length=2000)


@router.get("/settings")
def get_settings_view(
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> dict[str, object]:
    row = config_for(db, user)
    db.commit()
    return settings_out(row)


@router.put("/settings")
def put_settings(
    payload: SettingsUpdate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> dict[str, object]:
    row = save_settings(
        db,
        user,
        consent_granted=payload.consent_granted,
        api_key=payload.api_key,
        clear_key=payload.clear_key,
        monthly_cap_micros=payload.monthly_cap_micros,
        cap_provided="monthly_cap_micros" in payload.model_fields_set,
    )
    return settings_out(row)


@router.get("/usage")
def list_usage(
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> dict[str, object]:
    rows = db.scalars(
        select(UsageLedger)
        .where(UsageLedger.user_id == user.id)
        .order_by(UsageLedger.created_at.desc())
    ).all()
    return {
        "entries": [
            {
                "id": str(row.id),
                "request_id": str(row.request_id),
                "provider": row.provider,
                "model": row.model,
                "input_tokens": row.input_tokens,
                "output_tokens": row.output_tokens,
                "cost_micros": row.cost_micros,
                "price_table_version": row.price_table_version,
            }
            for row in rows
        ]
    }


@router.post("/proposals", status_code=202)
def create_proposal(
    payload: ProposalCreate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> dict[str, object]:
    request = start_proposal(db, user, payload.page_id, payload.instruction)
    return {"id": str(request.id), "status": request.status}


@router.get("/requests/{request_id}")
def get_request(
    request_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> dict[str, object]:
    reconcile_running(db, user.id)
    db.commit()
    row = db.scalar(
        select(AIRequest).where(AIRequest.id == request_id, AIRequest.user_id == user.id)
    )
    if row is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404, detail={"code": "not_found", "message": "Nie znaleziono żądania."}
        )
    proposal = db.scalar(
        select(AIProposal).where(AIProposal.request_id == row.id, AIProposal.user_id == user.id)
    )
    return {
        "id": str(row.id),
        "status": row.status,
        "error_code": row.error_code,
        "model": row.model,
        "input_tokens": row.input_tokens,
        "output_tokens": row.output_tokens,
        "proposal": proposal_out(proposal) if proposal is not None else None,
    }


@router.post("/requests/{request_id}/cancel")
def cancel(
    request_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> dict[str, object]:
    row = cancel_request(db, user, request_id)
    return {"id": str(row.id), "status": row.status}


@router.get("/proposals")
def list_proposals_view(
    page_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> dict[str, object]:
    rows = list_proposals(db, user, page_id)
    return {"proposals": [proposal_out(row) for row in rows]}


@router.get("/proposals/{proposal_id}")
def get_proposal(
    proposal_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> dict[str, object]:
    row = db.scalar(
        select(AIProposal).where(AIProposal.id == proposal_id, AIProposal.user_id == user.id)
    )
    if row is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404, detail={"code": "not_found", "message": "Nie znaleziono propozycji."}
        )
    return proposal_out(row)


@router.post("/proposals/{proposal_id}/accept")
def accept(
    proposal_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> dict[str, object]:
    return accept_proposal(db, user, proposal_id)


@router.post("/proposals/{proposal_id}/reject")
def reject(
    proposal_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> dict[str, object]:
    return proposal_out(reject_proposal(db, user, proposal_id))


@router.post("/proposals/{proposal_id}/undo")
def undo(
    proposal_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> dict[str, object]:
    return undo_proposal(db, user, proposal_id)
