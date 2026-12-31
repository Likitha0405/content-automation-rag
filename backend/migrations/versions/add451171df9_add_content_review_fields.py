"""add content review fields

Revision ID: add451171df9
Revises: 6d682925d136
Create Date: 2026-12-31 08:38:35.764577

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = 'add451171df9'
down_revision: Union[str, Sequence[str], None] = '6d682925d136'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("generated_content", sa.Column("original_body", sa.Text(), nullable=True))
    op.add_column("generated_content", sa.Column("reviewed_by", sa.Integer(), nullable=True))
    op.add_column("generated_content", sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("generated_content", sa.Column("rejection_reason", sa.Text(), nullable=True))
    op.create_foreign_key(
        op.f("fk_generated_content_reviewed_by_users"), "generated_content", "users",
        ["reviewed_by"], ["id"], ondelete="SET NULL",
    )
    op.drop_constraint(op.f("ck_generated_content_status"), "generated_content", type_="check")
    op.create_check_constraint(
        op.f("ck_generated_content_status"), "generated_content",
        "status IN ('draft', 'pending_approval', 'approved', 'rejected', 'archived')",
    )
    # for drafts saved earlier, the saved text is the only version we have
    op.execute("UPDATE generated_content SET original_body = body")


def downgrade() -> None:
    op.drop_constraint(op.f("ck_generated_content_status"), "generated_content", type_="check")
    op.execute("UPDATE generated_content SET status = 'draft' WHERE status = 'archived'")
    op.create_check_constraint(
        op.f("ck_generated_content_status"), "generated_content",
        "status IN ('draft', 'pending_approval', 'approved', 'rejected')",
    )
    op.drop_constraint(op.f("fk_generated_content_reviewed_by_users"), "generated_content", type_="foreignkey")
    op.drop_column("generated_content", "rejection_reason")
    op.drop_column("generated_content", "reviewed_at")
    op.drop_column("generated_content", "reviewed_by")
    op.drop_column("generated_content", "original_body")