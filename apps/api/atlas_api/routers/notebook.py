from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from atlas_api.deps import db_session, require_csrf, require_user
from atlas_api.documents import (
    DocumentError,
    empty_document,
    linked_page_ids,
    plain_text,
    top_level_blocks,
    validate_document,
)
from atlas_api.models import (
    Block,
    Folder,
    Page,
    PageLink,
    PagePlacement,
    PageSaveReceipt,
    PageVersion,
    User,
    Workspace,
)
from atlas_api.schemas import (
    BlockOut,
    FolderCreate,
    FolderOut,
    FolderUpdate,
    PageCreate,
    PageLinkOut,
    PageMove,
    PageOut,
    PageSave,
    PageSummary,
    PlacementCreate,
    SearchHit,
    SearchOut,
    TrashOut,
    TreeOut,
    VersionAction,
    VersionOut,
)
from atlas_api.search_text import snippet_for

router = APIRouter(prefix="/api/v1", tags=["notebook"])


def _not_found(message: str) -> HTTPException:
    return HTTPException(status_code=404, detail={"code": "not_found", "message": message})


def _bad(message: str) -> HTTPException:
    return HTTPException(status_code=422, detail={"code": "validation_error", "message": message})


def _workspace(db: Session, user: User) -> Workspace:
    workspace = db.scalar(
        select(Workspace).where(Workspace.user_id == user.id).order_by(Workspace.created_at)
    )
    if workspace is None:
        raise _not_found("Nie znaleziono obszaru roboczego.")
    return workspace


def _folder(db: Session, user: User, folder_id: uuid.UUID, *, live: bool = True) -> Folder:
    folder = db.scalar(select(Folder).where(Folder.id == folder_id, Folder.user_id == user.id))
    if folder is None or (live and folder.deleted_at is not None):
        raise _not_found("Nie znaleziono folderu.")
    return folder


def _page(db: Session, user: User, page_id: uuid.UUID, *, live: bool = True) -> Page:
    page = db.scalar(select(Page).where(Page.id == page_id, Page.user_id == user.id))
    if page is None or (live and page.deleted_at is not None):
        raise _not_found("Nie znaleziono strony.")
    return page


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _refresh_search(db: Session, page: Page) -> None:
    db.execute(
        text(
            """
            UPDATE pages
            SET search_vector = to_tsvector(
                'simple',
                unaccent(coalesce(title, '') || ' ' || coalesce(plain_text, ''))
            )
            WHERE id = :page_id AND user_id = :user_id
            """
        ),
        {"page_id": page.id, "user_id": page.user_id},
    )


def _replace_blocks(db: Session, page: Page, document: dict[str, Any]) -> None:
    db.execute(delete(Block).where(Block.page_id == page.id, Block.user_id == page.user_id))
    db.flush()
    for position, node in enumerate(top_level_blocks(document)):
        db.add(
            Block(
                user_id=page.user_id,
                page_id=page.id,
                position=position,
                block_type=str(node.get("type")),
                content=node,
            )
        )


def _replace_links(db: Session, page: Page, document: dict[str, Any]) -> None:
    targets = linked_page_ids(document)
    for target_id in targets:
        if target_id == page.id:
            raise _bad("Strona nie może odwoływać się do samej siebie.")
        target = db.scalar(
            select(Page).where(
                Page.id == target_id,
                Page.user_id == page.user_id,
                Page.deleted_at.is_(None),
            )
        )
        if target is None:
            raise _bad("Odnośnik wskazuje stronę, której nie ma w tym obszarze.")
    db.execute(
        delete(PageLink).where(PageLink.from_page_id == page.id, PageLink.user_id == page.user_id)
    )
    db.flush()
    for target_id in targets:
        db.add(PageLink(user_id=page.user_id, from_page_id=page.id, to_page_id=target_id))


def _store_version(db: Session, page: Page) -> None:
    db.add(
        PageVersion(
            user_id=page.user_id,
            page_id=page.id,
            version=page.version,
            title=page.title,
            content=page.content,
            plain_text=page.plain_text,
        )
    )


def _page_out(db: Session, page: Page) -> PageOut:
    blocks = db.scalars(
        select(Block)
        .where(Block.page_id == page.id, Block.user_id == page.user_id)
        .order_by(Block.position)
    ).all()
    backlink_rows = db.execute(
        select(Page.id, Page.title)
        .join(PageLink, PageLink.from_page_id == Page.id)
        .where(
            PageLink.to_page_id == page.id,
            PageLink.user_id == page.user_id,
            Page.user_id == page.user_id,
            Page.deleted_at.is_(None),
        )
        .order_by(Page.title)
    ).all()
    placements = db.scalars(
        select(PagePlacement.folder_id).where(
            PagePlacement.page_id == page.id,
            PagePlacement.user_id == page.user_id,
        )
    ).all()
    return PageOut(
        id=page.id,
        title=page.title,
        folder_id=page.folder_id,
        parent_page_id=page.parent_page_id,
        version=page.version,
        content=page.content,
        plain_text=page.plain_text,
        deleted_at=_iso(page.deleted_at),
        blocks=[
            BlockOut(
                id=block.id,
                position=block.position,
                block_type=block.block_type,
                content=block.content,
            )
            for block in blocks
        ],
        backlinks=[PageLinkOut(page_id=row.id, title=row.title) for row in backlink_rows],
        placements=list(placements),
    )


def _summary(page: Page) -> PageSummary:
    return PageSummary(
        id=page.id,
        title=page.title,
        folder_id=page.folder_id,
        parent_page_id=page.parent_page_id,
        version=page.version,
    )


def _folder_out(folder: Folder) -> FolderOut:
    return FolderOut(
        id=folder.id,
        name=folder.name,
        parent_id=folder.parent_id,
        deleted_at=_iso(folder.deleted_at),
    )


def _descendant_folder_ids(db: Session, user: User, root_id: uuid.UUID) -> set[uuid.UUID]:
    found = {root_id}
    pending = [root_id]
    while pending:
        current = pending.pop()
        children = db.scalars(
            select(Folder.id).where(Folder.user_id == user.id, Folder.parent_id == current)
        ).all()
        for child_id in children:
            if child_id not in found:
                found.add(child_id)
                pending.append(child_id)
    return found


def _apply_document(db: Session, page: Page, title: str, document: dict[str, Any]) -> None:
    page.title = title
    page.content = document
    page.plain_text = plain_text(document)
    page.updated_at = datetime.now(UTC)
    db.flush()
    _replace_blocks(db, page, document)
    _replace_links(db, page, document)
    _refresh_search(db, page)


def _conflict(db: Session, page: Page) -> HTTPException:
    current = _page_out(db, page)
    return HTTPException(
        status_code=409,
        detail={
            "code": "version_conflict",
            "message": "Strona zmieniła się w innej karcie. Wybierz, którą wersję zachować.",
            "current": current.model_dump(mode="json"),
        },
    )


@router.get("/workspace/tree", response_model=TreeOut)
def workspace_tree(
    db: Session = Depends(db_session), user: User = Depends(require_user)
) -> TreeOut:
    folders = db.scalars(
        select(Folder)
        .where(Folder.user_id == user.id, Folder.deleted_at.is_(None))
        .order_by(Folder.name)
    ).all()
    pages = db.scalars(
        select(Page).where(Page.user_id == user.id, Page.deleted_at.is_(None)).order_by(Page.title)
    ).all()
    placements = db.scalars(select(PagePlacement).where(PagePlacement.user_id == user.id)).all()
    live_folder_ids = {folder.id for folder in folders}
    live_page_ids = {page.id for page in pages}
    return TreeOut(
        folders=[_folder_out(folder) for folder in folders],
        pages=[_summary(page) for page in pages],
        placements=[
            {"page_id": item.page_id, "folder_id": item.folder_id}
            for item in placements
            if item.page_id in live_page_ids and item.folder_id in live_folder_ids
        ],
    )


@router.post("/folders", response_model=FolderOut, status_code=201)
def create_folder(
    payload: FolderCreate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> FolderOut:
    workspace = _workspace(db, user)
    if payload.parent_id is not None:
        _folder(db, user, payload.parent_id)
    folder = Folder(
        user_id=user.id,
        workspace_id=workspace.id,
        parent_id=payload.parent_id,
        name=payload.name.strip(),
    )
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return _folder_out(folder)


@router.patch("/folders/{folder_id}", response_model=FolderOut)
def update_folder(
    folder_id: uuid.UUID,
    payload: FolderUpdate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> FolderOut:
    folder = _folder(db, user, folder_id)
    if payload.name is not None:
        folder.name = payload.name.strip()
    if "parent_id" in payload.model_fields_set:
        if payload.parent_id == folder.id:
            raise _bad("Folder nie może być własnym rodzicem.")
        if payload.parent_id is not None:
            _folder(db, user, payload.parent_id)
            if payload.parent_id in _descendant_folder_ids(db, user, folder.id):
                raise _bad("Nie można przenieść folderu do jego podfolderu.")
        folder.parent_id = payload.parent_id
    db.commit()
    db.refresh(folder)
    return _folder_out(folder)


@router.delete("/folders/{folder_id}", response_model=FolderOut)
def trash_folder(
    folder_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> FolderOut:
    folder = _folder(db, user, folder_id)
    now = datetime.now(UTC)
    ids = _descendant_folder_ids(db, user, folder.id)
    folders = db.scalars(select(Folder).where(Folder.user_id == user.id, Folder.id.in_(ids))).all()
    for item in folders:
        if item.deleted_at is None:
            item.deleted_at = now
    pages = db.scalars(
        select(Page).where(
            Page.user_id == user.id,
            Page.folder_id.in_(ids),
            Page.deleted_at.is_(None),
        )
    ).all()
    for page in pages:
        remaining = db.scalar(
            select(PagePlacement).where(
                PagePlacement.page_id == page.id,
                PagePlacement.user_id == user.id,
                PagePlacement.folder_id.notin_(ids),
            )
        )
        if remaining is not None:
            live_folder = db.scalar(
                select(Folder).where(
                    Folder.id == remaining.folder_id,
                    Folder.user_id == user.id,
                    Folder.deleted_at.is_(None),
                )
            )
            if live_folder is not None:
                page.folder_id = live_folder.id
                db.delete(remaining)
                continue
        page.deleted_at = now
        page.trash_folder_id = folder.id
    db.commit()
    db.refresh(folder)
    return _folder_out(folder)


@router.post("/folders/{folder_id}/restore", response_model=FolderOut)
def restore_folder(
    folder_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> FolderOut:
    folder = _folder(db, user, folder_id, live=False)
    if folder.deleted_at is None:
        return _folder_out(folder)
    if folder.parent_id is not None:
        parent = db.scalar(
            select(Folder).where(Folder.id == folder.parent_id, Folder.user_id == user.id)
        )
        if parent is not None and parent.deleted_at is not None:
            raise _bad("Najpierw przywróć folder nadrzędny.")
    ids = _descendant_folder_ids(db, user, folder.id)
    stamp = folder.deleted_at
    folders = db.scalars(select(Folder).where(Folder.user_id == user.id, Folder.id.in_(ids))).all()
    for item in folders:
        if item.deleted_at == stamp:
            item.deleted_at = None
    pages = db.scalars(
        select(Page).where(
            Page.user_id == user.id,
            Page.trash_folder_id == folder.id,
            Page.deleted_at.is_not(None),
        )
    ).all()
    for page in pages:
        page.deleted_at = None
        page.trash_folder_id = None
    db.commit()
    db.refresh(folder)
    return _folder_out(folder)


@router.post("/pages", response_model=PageOut, status_code=201)
def create_page(
    payload: PageCreate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    workspace = _workspace(db, user)
    if payload.folder_id is not None:
        _folder(db, user, payload.folder_id)
    if payload.parent_page_id is not None:
        _page(db, user, payload.parent_page_id)
    document = empty_document()
    page = Page(
        user_id=user.id,
        workspace_id=workspace.id,
        folder_id=payload.folder_id,
        parent_page_id=payload.parent_page_id,
        title=payload.title.strip(),
        version=1,
        content=document,
        plain_text="",
    )
    db.add(page)
    db.flush()
    _apply_document(db, page, page.title, document)
    _store_version(db, page)
    db.commit()
    db.refresh(page)
    return _page_out(db, page)


@router.get("/pages/{page_id}", response_model=PageOut)
def get_page(
    page_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> PageOut:
    page = _page(db, user, page_id, live=False)
    if page.deleted_at is not None:
        raise _not_found("Nie znaleziono strony.")
    return _page_out(db, page)


@router.put("/pages/{page_id}", response_model=PageOut)
def save_page(
    page_id: uuid.UUID,
    payload: PageSave,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    page = db.scalar(
        select(Page).where(Page.id == page_id, Page.user_id == user.id).with_for_update()
    )
    if page is None or page.deleted_at is not None:
        raise _not_found("Nie znaleziono strony.")
    receipt = db.scalar(
        select(PageSaveReceipt).where(
            PageSaveReceipt.user_id == user.id,
            PageSaveReceipt.idempotency_key == payload.idempotency_key,
        )
    )
    if receipt is not None:
        if receipt.page_id != page.id:
            raise _bad("Klucz zapisu należy do innej strony.")
        if receipt.result_version != page.version:
            raise _conflict(db, page)
        db.commit()
        return _page_out(db, page)
    if page.version != payload.base_version:
        raise _conflict(db, page)
    try:
        document = validate_document(payload.content)
    except DocumentError as exc:
        raise _bad(str(exc)) from exc
    page.version = page.version + 1
    _apply_document(db, page, payload.title.strip(), document)
    _store_version(db, page)
    db.add(
        PageSaveReceipt(
            user_id=user.id,
            page_id=page.id,
            idempotency_key=payload.idempotency_key,
            result_version=page.version,
        )
    )
    db.commit()
    db.refresh(page)
    return _page_out(db, page)


@router.patch("/pages/{page_id}", response_model=PageOut)
def move_page(
    page_id: uuid.UUID,
    payload: PageMove,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    page = _page(db, user, page_id)
    if "folder_id" in payload.model_fields_set:
        if payload.folder_id is not None:
            _folder(db, user, payload.folder_id)
        page.folder_id = payload.folder_id
    if "parent_page_id" in payload.model_fields_set:
        if payload.parent_page_id == page.id:
            raise _bad("Strona nie może być własną podstroną.")
        if payload.parent_page_id is not None:
            parent = _page(db, user, payload.parent_page_id)
            cursor: Page | None = parent
            seen = {page.id}
            while cursor is not None:
                if cursor.id in seen:
                    raise _bad("Nie można przenieść strony pod jej podstronę.")
                seen.add(cursor.id)
                if cursor.parent_page_id is None:
                    break
                cursor = db.scalar(
                    select(Page).where(Page.id == cursor.parent_page_id, Page.user_id == user.id)
                )
        page.parent_page_id = payload.parent_page_id
    db.commit()
    db.refresh(page)
    return _page_out(db, page)


@router.delete("/pages/{page_id}", response_model=PageSummary)
def trash_page(
    page_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageSummary:
    page = _page(db, user, page_id)
    page.deleted_at = datetime.now(UTC)
    db.commit()
    db.refresh(page)
    return _summary(page)


@router.post("/pages/{page_id}/restore", response_model=PageOut)
def restore_page(
    page_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    page = _page(db, user, page_id, live=False)
    if page.folder_id is not None:
        folder = db.scalar(
            select(Folder).where(Folder.id == page.folder_id, Folder.user_id == user.id)
        )
        if folder is not None and folder.deleted_at is not None:
            raise _bad("Najpierw przywróć folder tej strony.")
    page.deleted_at = None
    page.trash_folder_id = None
    db.commit()
    db.refresh(page)
    return _page_out(db, page)


@router.get("/pages/{page_id}/versions", response_model=list[VersionOut])
def list_versions(
    page_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> list[VersionOut]:
    page = _page(db, user, page_id, live=False)
    rows = db.scalars(
        select(PageVersion)
        .where(PageVersion.page_id == page.id, PageVersion.user_id == user.id)
        .order_by(PageVersion.version.desc())
    ).all()
    return [
        VersionOut(
            id=row.id,
            version=row.version,
            title=row.title,
            created_at=row.created_at.isoformat(),
        )
        for row in rows
    ]


def _restore_snapshot(
    db: Session, user: User, page: Page, snapshot: PageVersion, base_version: int
) -> PageOut:
    locked = db.scalar(
        select(Page).where(Page.id == page.id, Page.user_id == user.id).with_for_update()
    )
    if locked is None or locked.deleted_at is not None:
        raise _not_found("Nie znaleziono strony.")
    if locked.version != base_version:
        raise _conflict(db, locked)
    locked.version = locked.version + 1
    _apply_document(db, locked, snapshot.title, snapshot.content)
    _store_version(db, locked)
    db.commit()
    db.refresh(locked)
    return _page_out(db, locked)


@router.post("/pages/{page_id}/versions/{version_id}/restore", response_model=PageOut)
def restore_version(
    page_id: uuid.UUID,
    version_id: uuid.UUID,
    payload: VersionAction,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    page = _page(db, user, page_id)
    snapshot = db.scalar(
        select(PageVersion).where(
            PageVersion.id == version_id,
            PageVersion.page_id == page.id,
            PageVersion.user_id == user.id,
        )
    )
    if snapshot is None:
        raise _not_found("Nie znaleziono wersji.")
    return _restore_snapshot(db, user, page, snapshot, payload.base_version)


@router.post("/pages/{page_id}/undo", response_model=PageOut)
def undo_page(
    page_id: uuid.UUID,
    payload: VersionAction,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    page = _page(db, user, page_id)
    previous = db.scalar(
        select(PageVersion).where(
            PageVersion.page_id == page.id,
            PageVersion.user_id == user.id,
            PageVersion.version == page.version - 1,
        )
    )
    if previous is None:
        raise HTTPException(
            status_code=409,
            detail={"code": "nothing_to_undo", "message": "Nie ma wcześniejszej wersji."},
        )
    return _restore_snapshot(db, user, page, previous, payload.base_version)


@router.post("/pages/{page_id}/placements", response_model=PageOut)
def add_placement(
    page_id: uuid.UUID,
    payload: PlacementCreate,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> PageOut:
    page = _page(db, user, page_id)
    _folder(db, user, payload.folder_id)
    existing = db.scalar(
        select(PagePlacement).where(
            PagePlacement.page_id == page.id,
            PagePlacement.folder_id == payload.folder_id,
            PagePlacement.user_id == user.id,
        )
    )
    if existing is None and page.folder_id != payload.folder_id:
        db.add(PagePlacement(user_id=user.id, page_id=page.id, folder_id=payload.folder_id))
        db.commit()
    db.refresh(page)
    return _page_out(db, page)


@router.get("/trash", response_model=TrashOut)
def list_trash(db: Session = Depends(db_session), user: User = Depends(require_user)) -> TrashOut:
    folders = db.scalars(
        select(Folder)
        .where(Folder.user_id == user.id, Folder.deleted_at.is_not(None))
        .order_by(Folder.name)
    ).all()
    pages = db.scalars(
        select(Page)
        .where(Page.user_id == user.id, Page.deleted_at.is_not(None))
        .order_by(Page.title)
    ).all()
    return TrashOut(
        folders=[_folder_out(folder) for folder in folders],
        pages=[_summary(page) for page in pages],
    )


@router.get("/search", response_model=SearchOut)
def search_pages(
    q: str = Query(default="", max_length=200),
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> SearchOut:
    query = q.strip()
    if not query:
        raise _bad("Podaj frazę wyszukiwania.")
    rows = db.execute(
        text(
            """
            SELECT id, title
            FROM pages
            WHERE user_id = :user_id
              AND deleted_at IS NULL
              AND search_vector @@ plainto_tsquery('simple', unaccent(:query))
            ORDER BY ts_rank(search_vector, plainto_tsquery('simple', unaccent(:query))) DESC,
                     title ASC
            LIMIT 50
            """
        ),
        {"user_id": user.id, "query": query},
    ).all()
    pages = {
        page.id: page
        for page in db.scalars(select(Page).where(Page.id.in_([row.id for row in rows]))).all()
    }
    hits: list[SearchHit] = []
    for row in rows:
        page = pages.get(row.id)
        snippet = snippet_for(page.content, query, row.title) if page is not None else ""
        hits.append(SearchHit(page_id=row.id, title=row.title, snippet=snippet))
    return SearchOut(query=query, hits=hits)
