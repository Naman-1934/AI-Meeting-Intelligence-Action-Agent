import uuid

# Enum = when you want the safety and autocomplete of an Enum, but still need your values to act like regular text strings.
from enum import StrEnum

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Float, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.transcript import Transcript


class DecisionStatus(StrEnum):
    DECIDED="decided"
    PENDING="pending"
    REVISITED="revisited"
    CANCELLED="cancelled"

class Decision(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "decisions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('decided', 'pending', 'revisited', 'cancelled',)",
            name="valid_decision_status",
        ),
        CheckConstraint(
            "evidence_timestamp_seconds IS NULL OR evidence_timestamp_seconds >= 0",
            name="non_negative_evidence_timestamp",
        ),
        Index("ix_decisions_meeting_id_status", "meeting_id", "status"),
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    transcript_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("transcripts.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    owner_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=DecisionStatus.DECIDED.value,
        server_default = DecisionStatus.DECIDED.value,
    )

    evidence_quote: Mapped[str | None] = mapped_column(
        Float,
        nullable=True
    )

    evidence_timestamp_seconds: Mapped[str | None] = mapped_column(
        Float,
        nullable=True,
    )

    meeting: Mapped["Meeting"] = relationship()
    transcript: Mapped["Transcript | None"] = relationship()