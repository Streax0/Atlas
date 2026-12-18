"""remember which folder trash removed a page

Revision ID: 0004_trash_folder
Revises: 0003_workspace_pages
Create Date: 2026-12-18
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004_trash_folder"
down_revision: Union[str, Sequence[str], None] = "0003_workspace_pages"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "pages",
        sa.Column("trash_folder_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_pages_trash_folder_id",
        "pages",
        "folders",
        ["trash_folder_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_pages_trash_folder_id", "pages", type_="foreignkey")
    op.drop_column("pages", "trash_folder_id")
