from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import RecordMixin, allowed
from datetime import datetime

from sqlalchemy import DateTime


class GeneratedContent(RecordMixin, Base):
    __tablename__ = "generated_content"
    __table_args__ = (
        allowed("status", "draft", "pending_approval", "approved", "rejected", "archived"),
    )

    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), index=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    platform: Mapped[str] = mapped_column(String(20))
    content_type: Mapped[str] = mapped_column(String(30))
    tone: Mapped[str] = mapped_column(String(30))
    topic: Mapped[str] = mapped_column(String(300))
    objective: Mapped[str | None] = mapped_column(String(40))
    audience: Mapped[str | None] = mapped_column(String(200))
    headline: Mapped[str | None] = mapped_column(String(200))
    original_body: Mapped[str | None] = mapped_column(Text)  # what the AI first wrote
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    hashtags: Mapped[str | None] = mapped_column(Text)
    call_to_action: Mapped[str | None] = mapped_column(Text)
    sources: Mapped[list] = mapped_column(JSONB, default=list)  # for "Sources used"
    status: Mapped[str] = mapped_column(String(20), default="draft")

    schedules: Mapped[list["PublishingSchedule"]] = relationship(back_populates="content")