import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.meeting_file import MeetingFile


class Transcript(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "transcripts"
    __table_args__ = (
        CheckConstraint("version_number >= 1", name="positive_version_number"),
        UniqueConstraint("meeting_id", "version_number", name="meeting_version"),
        Index("uq_transcripts_one_current_per_meeting", "meeting_id", unique=True, postgresql_where=text("is_current  = true"))
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid = True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable = False,
        index=True,
    )

    meeting_file_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("meeting_files.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )

    is_current: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    full_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    language: Mapped[str] = mapped_column(
        String(20),
        nullable=True,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    segments: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
    )

    meeting: Mapped["Meeting"] = relationship()
    meeting_file: Mapped["MeetingFile | None"] = relationship() 

