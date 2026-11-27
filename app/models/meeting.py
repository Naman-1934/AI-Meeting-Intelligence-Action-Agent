import uuid
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

# Importing User directly at the top of meeting.py can cause circular import bugs once models reference each other. Putting the import inside if TYPE_CHECKING: means VS Code/Pylance sees the User type for autocomplete, while Python skips that import at runtime.
if TYPE_CHECKING:
    from app.models.user import User

class MeetingStatus(StrEnum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIALLY_COMPLETED = "partially_completed"

class Meeting(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "meetings"
    __table_args__ = (
        CheckConstraint(
            "status IN ('uploaded', 'queued', 'transcribing', 'analyzing', "
            "'completed', 'failed', 'partially_completed')",
            name="valid_meeting_status",
    
        ),
        Index("ix_meetings_user_id_created_at", "user_id", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(

        # UUID(as_uuid=True) — Matches the exact column type of users.id.
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,

        # index=True — PostgreSQL does not automatically index foreign keys; adding index=True speeds up lookups and cascades.
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    meeting_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=MeetingStatus.UPLOADED.value,
        server_default=MeetingStatus.UPLOADED.value,
        index=True,
    )

# relationship() lets you access meeting.user in Python without writing a manual JOIN.
    user: Mapped["User"] = relationship()
    
