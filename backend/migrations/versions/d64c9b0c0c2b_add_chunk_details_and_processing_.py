"""add chunk details and processing statuses

Revision ID: d64c9b0c0c2b
Revises: e557d6771262
Create Date: 2026-12-29 08:43:23.918700

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = 'd64c9b0c0c2b'
down_revision: Union[str, Sequence[str], None] = 'e557d6771262'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(op.f("ck_documents_status"), "documents", type_="check")
    # existing documents have no chunks yet, so they need processing again
    op.execute("UPDATE documents SET status = 'uploaded' WHERE status IN ('ready', 'processing')")
    op.create_check_constraint(
        op.f("ck_documents_status"), "documents",
        "status IN ('uploaded', 'extracting', 'chunking', 'embedding', 'ready', 'failed')",
    )
    op.add_column("document_chunks", sa.Column("user_id", sa.Integer(), nullable=True))
    op.add_column("document_chunks", sa.Column("char_count", sa.Integer(), server_default="0", nullable=False))
    op.add_column("document_chunks", sa.Column("embedding_model", sa.String(length=100), nullable=True))
    op.create_index(op.f("ix_document_chunks_user_id"), "document_chunks", ["user_id"])
    op.create_foreign_key(
        op.f("fk_document_chunks_user_id_users"), "document_chunks", "users",
        ["user_id"], ["id"], ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("fk_document_chunks_user_id_users"), "document_chunks", type_="foreignkey")
    op.drop_index(op.f("ix_document_chunks_user_id"), table_name="document_chunks")
    op.drop_column("document_chunks", "embedding_model")
    op.drop_column("document_chunks", "char_count")
    op.drop_column("document_chunks", "user_id")
    op.drop_constraint(op.f("ck_documents_status"), "documents", type_="check")
    op.execute("UPDATE documents SET status = 'uploaded' WHERE status IN ('extracting', 'chunking', 'embedding')")
    op.create_check_constraint(
        op.f("ck_documents_status"), "documents",
        "status IN ('uploaded', 'processing', 'ready', 'failed')",
    )
