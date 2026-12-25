from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    id: UUID
    email: str


class WorkspaceOut(BaseModel):
    id: UUID
    name: str


class WorkspaceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    user_id: UUID | None = None


class CsrfOut(BaseModel):
    csrf_token: str


class FolderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    parent_id: UUID | None = None
    user_id: UUID | None = None


class FolderUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    parent_id: UUID | None = None
    user_id: UUID | None = None


class FolderOut(BaseModel):
    id: UUID
    name: str
    parent_id: UUID | None
    deleted_at: str | None = None


class PageCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    folder_id: UUID | None = None
    parent_page_id: UUID | None = None
    user_id: UUID | None = None


class PageSave(BaseModel):
    base_version: int = Field(ge=1)
    idempotency_key: str = Field(min_length=8, max_length=64)
    title: str = Field(min_length=1, max_length=200)
    content: dict[str, object]
    user_id: UUID | None = None


class PageMove(BaseModel):
    folder_id: UUID | None = None
    parent_page_id: UUID | None = None
    user_id: UUID | None = None


class VersionAction(BaseModel):
    base_version: int = Field(ge=1)
    user_id: UUID | None = None


class PlacementCreate(BaseModel):
    folder_id: UUID
    user_id: UUID | None = None


class BlockOut(BaseModel):
    id: UUID
    position: int
    block_type: str
    content: dict[str, object]


class PageLinkOut(BaseModel):
    page_id: UUID
    title: str


class PageOut(BaseModel):
    id: UUID
    title: str
    folder_id: UUID | None
    parent_page_id: UUID | None
    version: int
    content: dict[str, object]
    plain_text: str
    deleted_at: str | None
    blocks: list[BlockOut]
    backlinks: list[PageLinkOut]
    placements: list[UUID]


class PageSummary(BaseModel):
    id: UUID
    title: str
    folder_id: UUID | None
    parent_page_id: UUID | None
    version: int


class VersionOut(BaseModel):
    id: UUID
    version: int
    title: str
    created_at: str


class TreeOut(BaseModel):
    folders: list[FolderOut]
    pages: list[PageSummary]
    placements: list[dict[str, UUID]]


class SearchHit(BaseModel):
    page_id: UUID
    title: str
    snippet: str


class SearchOut(BaseModel):
    query: str
    hits: list[SearchHit]


class TrashOut(BaseModel):
    folders: list[FolderOut]
    pages: list[PageSummary]


class DocumentOut(BaseModel):
    id: UUID
    filename: str
    mime_type: str
    size_bytes: int
    sha256: str
    status: str
    document_version: int
    page_count: int | None
    status_detail: str | None
    created_at: str
    updated_at: str


class DocumentDetail(DocumentOut):
    extracted_text: str | None
