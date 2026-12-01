import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.transcript import Transcript


class MeetingSummary(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "meeting_summaries"
    __table_args__ = (
        CheckConstraint("version_number >= 1", name="positive_version_number"),
        UniqueConstraint("meeting_id", "version_number", name="meeting_summary_version"),
        Index("uq_meeting_summaries_one_current_per_meeting", "meeting_id"  ,unique=True, postgresql_where = text("is_current = true"))
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    transcript_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("transcripts.id", ondelete="CASCADE"),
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

    executive_summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    discussion_points: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )

    provider: Mapped[str]= mapped_column(
        String(50),
        nullable=False,
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    meeting: Mapped["Meeting"] = relationship()
    Transcript: Mapped["Transcript | None"] = relationship()


