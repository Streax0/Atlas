"""AI bigint money columns and persistent cancel flag

Revision ID: 0006_ai_bigint_cancel
Revises: 0005_ai_platform
Create Date: 2026-12-24
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0006_ai_bigint_cancel"
down_revision: str | Sequence[str] | None = "0005_ai_platform"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "ai_provider_configs",
        "monthly_cap_micros",
        type_=sa.BigInteger(),
        existing_type=sa.Integer(),
    )
    op.alter_column(
        "usage_ledger", "cost_micros", type_=sa.BigInteger(), existing_type=sa.Integer()
    )
    op.add_column(
        "ai_requests",
        sa.Column(
            "cancel_requested",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )


def downgrade() -> None:
    op.drop_column("ai_requests", "cancel_requested")
    op.alter_column(
        "usage_ledger", "cost_micros", type_=sa.Integer(), existing_type=sa.BigInteger()
    )
    op.alter_column(
        "ai_provider_configs",
        "monthly_cap_micros",
        type_=sa.Integer(),
        existing_type=sa.BigInteger(),
    )
