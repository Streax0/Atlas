from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from atlas_api.deps import db_session, require_csrf, require_user
from atlas_api.models import User, Workspace
from atlas_api.schemas import WorkspaceOut, WorkspaceUpdate

router = APIRouter(prefix="/api/v1/workspaces", tags=["workspaces"])


def _owned(db: Session, workspace_id: UUID, user: User) -> Workspace:
    workspace = db.scalar(
        select(Workspace).where(Workspace.id == workspace_id, Workspace.user_id == user.id)
    )
    if workspace is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "not_found", "message": "Nie znaleziono obszaru roboczego."},
        )
    return workspace


@router.get("/current", response_model=WorkspaceOut)
def current_workspace(
    db: Session = Depends(db_session), user: User = Depends(require_user)
) -> WorkspaceOut:
    workspace = db.scalar(
        select(Workspace).where(Workspace.user_id == user.id).order_by(Workspace.created_at)
    )
    if workspace is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "not_found", "message": "Nie znaleziono obszaru roboczego."},
        )
    return WorkspaceOut(id=workspace.id, name=workspace.name)


@router.get("/{workspace_id}", response_model=WorkspaceOut)
def get_workspace(
    workspace_id: UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> WorkspaceOut:
    workspace = _owned(db, workspace_id, user)
    return WorkspaceOut(id=workspace.id, name=workspace.name)


@router.patch("/{workspace_id}", response_model=WorkspaceOut)
def update_workspace(
    workspace_id: UUID,
    payload: WorkspaceUpdate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> WorkspaceOut:
    workspace = _owned(db, workspace_id, user)
    if payload.name is not None:
        workspace.name = payload.name
    db.commit()
    db.refresh(workspace)
    return WorkspaceOut(id=workspace.id, name=workspace.name)
