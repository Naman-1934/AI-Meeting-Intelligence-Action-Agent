import uuid
from datetime import date

# StrEnum = Base class for string-backed enumerations.
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, Float, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.transcript import Transcript


class ActionItemPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class ActionItemStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class ActionItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "action_items"
    __table_args__ = (
        CheckConstraint(
        "priority IN ('low', 'medium', 'high', 'urgent')",
        name="valid_action_item_priority", 
    ),
    CheckConstraint(
        "status IN ('open', 'in_progress', 'completed', 'cancelled')",
        name="valid_action_item_status",
    ),
    CheckConstraint(
        "evidence_timestamp__seconds IS NULL OR evidence_timestamp_seconds >= 0",
        name="non_negative_evidence_timestamp",
    ),
    Index("ix_action_items_meeeting_id_status", "meeting_id", "status"),
    Index("ix_action_items_status_due_date", "status", "due_date"),

    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    transcript_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("transcripts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    ) 

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    owner_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        index=True,
    )

    due_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        index=True,
    )

    # By default, the priority of an action item is set to "medium" when it is created. The priority can be updated to "low", "high", or "urgent" as needed.
    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=ActionItemPriority.MEDIUM.value,
        server_default=ActionItemPriority.MEDIUM.value,
        index=True,
    )

    # By default, the status of an any action is set to "open" when it is created. The status can be updated to "in_progress", "completed", or "cancelled" as the action item progresses through its lifecycle.
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=ActionItemStatus.OPEN.value,
        server_default=ActionItemStatus.OPEN.value,
        index=True,
    )

    evidence_quote: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    ) 

    evidence_timestamp_seconds: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

meeting: Mapped["Meeting"] = relationship()
transcript: Mapped["Transcript" | None] = relationship()
