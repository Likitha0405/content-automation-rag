from pgvector.sqlalchemy import Vector
from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import RecordMixin, allowed

EMBEDDING_SIZE = 384  # output size of the all-MiniLM-L6-v2 model


class Document(RecordMixin, Base):
    __tablename__ = "documents"
    __table_args__ = (allowed("status", "uploaded", "processing", "ready", "failed"),)

    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), index=True)
    uploaded_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    filename: Mapped[str] = mapped_column(String(255))  # original name, for display only
    storage_key: Mapped[str | None] = mapped_column(String(100), unique=True)
    file_type: Mapped[str] = mapped_column(String(10))
    size_bytes: Mapped[int]
    status: Mapped[str] = mapped_column(String(20), default="uploaded")
    error_message: Mapped[str | None] = mapped_column(Text)
    # deferred: the long text is loaded only when we ask for it
    extracted_text: Mapped[str | None] = mapped_column(Text, deferred=True)

    chunks: Mapped[list["DocumentChunk"]] = relationship(
        back_populates="document", cascade="all, delete-orphan", passive_deletes=True
    )

class DocumentChunk(RecordMixin, Base):
    __tablename__ = "document_chunks"
    __table_args__ = (UniqueConstraint("document_id", "chunk_index"),)

    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    chunk_index: Mapped[int]
    page_number: Mapped[int | None]
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_SIZE))

    document: Mapped[Document] = relationship(back_populates="chunks")