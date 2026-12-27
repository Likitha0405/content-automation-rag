from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.content import GeneratedContent
from app.models.mixins import RecordMixin, allowed


class SocialAccount(RecordMixin, Base):
    __tablename__ = "social_accounts"
    __table_args__ = (UniqueConstraint("team_id", "platform", "external_id"),)

    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"))
    platform: Mapped[str] = mapped_column(String(20))
    external_id: Mapped[str] = mapped_column(String(100))
    account_name: Mapped[str] = mapped_column(String(150))
    access_token_encrypted: Mapped[str] = mapped_column(Text)
    refresh_token_encrypted: Mapped[str | None] = mapped_column(Text)
    token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PublishingSchedule(RecordMixin, Base):
    __tablename__ = "publishing_schedules"
    __table_args__ = (
        allowed("status", "pending", "processing", "published", "failed", "cancelled"),
        Index("ix_schedules_due", "status", "scheduled_at"),
    )

    content_id: Mapped[int] = mapped_column(ForeignKey("generated_content.id"), index=True)
    social_account_id: Mapped[int] = mapped_column(ForeignKey("social_accounts.id"))
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    attempts: Mapped[int] = mapped_column(default=0)
    error_message: Mapped[str | None] = mapped_column(Text)

    content: Mapped[GeneratedContent] = relationship(back_populates="schedules")
    account: Mapped[SocialAccount] = relationship()
    published_post: Mapped["PublishedPost | None"] = relationship(back_populates="schedule")


class PublishedPost(RecordMixin, Base):
    __tablename__ = "published_posts"

    schedule_id: Mapped[int] = mapped_column(ForeignKey("publishing_schedules.id"), unique=True)
    external_post_id: Mapped[str] = mapped_column(String(150))
    url: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    schedule: Mapped[PublishingSchedule] = relationship(back_populates="published_post")
    analytics: Mapped[list["AnalyticsRecord"]] = relationship(
        cascade="all, delete-orphan", passive_deletes=True
    )


class AnalyticsRecord(RecordMixin, Base):
    __tablename__ = "analytics_records"

    published_post_id: Mapped[int] = mapped_column(
        ForeignKey("published_posts.id", ondelete="CASCADE"), index=True
    )
    likes: Mapped[int | None]  # empty means the platform did not provide it
    comments: Mapped[int | None]
    views: Mapped[int | None]