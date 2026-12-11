import uuid
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.transcript import Transcript


class FollowUpDraftType(StrEnum):
    EMAIL = "email"
    SLACK_MESSAGE = "slack_message"
    MEETING_RECAP = "meeting_recap"

class FollowUpTone(StrEnum):
    PROFESSIONAL = "professional"
    CONCISE = "concise"
    FRIENDLY = "friendly"
    EXECUTIVE = "executive"

class FollowUpDraftStatus(StrEnum):
    DRAFT = "draft"
    APPROVED = "approved"
    SENT = "sent"
    DISCARDED = "discarded"

class FollowUpDraft(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "follow_up_drafts"
    __table_args__ = (
        CheckConstraint(
            "draft_type IN ('email', 'slack_message', 'meeting_recap')",
            name="valid_follow_up_draft_type",
        ),

        CheckConstraint(
            "tone ININ ('professional', 'concise', 'friendly', 'executive')",
            name="valid_follow_up_tone",
        ),

        CheckConstraint(
            "status IN ('draft', 'approved', 'sent', discarded')",
            name="valid_follow_up_draft_status"
        ),

        Index("ix_follow_up_drafts_meeting_id_status", "meeting_id", 'status'),
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    transcript_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("transcripts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    draft_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=FollowUpDraftType.EMAIL.value,
        server_default=FollowUpDraftType.EMAIL.value,
        index=True,
    )

    tone: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=FollowUpTone.PROFESSIONAL.value,
        server_default=FollowUpTone.PROFESSIONAL.value,
    )

    subject: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    body: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    recipients: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
        server_default=text("'[]'::jsonb"),
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=FollowUpDraftStatus.DRAFT.value,
        server_default=FollowUpDraftStatus.DRAFT.value,
        index=True,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    meeting: Mapped["Meeting"] = relationship()
    Transcript: Mapped["Transcript | None"] = relationship()
