from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import RecordMixin, allowed


class Team(RecordMixin, Base):
    __tablename__ = "teams"

    name: Mapped[str] = mapped_column(String(120))
    users: Mapped[list["User"]] = relationship(back_populates="team")


class User(RecordMixin, Base):
    __tablename__ = "users"
    __table_args__ = (allowed("role", "admin", "editor", "approver"),)

    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))  # never the real password
    role: Mapped[str] = mapped_column(String(20), default="editor")
    is_active: Mapped[bool] = mapped_column(default=True)

    team: Mapped[Team] = relationship(back_populates="users")
    profile: Mapped["UserProfile | None"] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )


class UserProfile(RecordMixin, Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    full_name: Mapped[str] = mapped_column(String(120))
    default_platform: Mapped[str | None] = mapped_column(String(20))
    default_tone: Mapped[str | None] = mapped_column(String(30))
    time_zone: Mapped[str] = mapped_column(String(60), default="Asia/Kolkata")

    user: Mapped[User] = relationship(back_populates="profile")