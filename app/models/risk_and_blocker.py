import uuid
from enum import StrEnum
from typing import TYPE_CHECKING

from app.models import meeting
from sqlalchemy import CheckConstraint, Float, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.transcript import Transcript


class RiskCategory(StrEnum):
    RISK="risk"
    BLOCKER = "blocker"

class RiskSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskStatus(StrEnum):
    OPEN = "open"
    MITIGATED = "mitigated"
    RESOLVED = "resolved"
    ACCEPTED = "accepted"

class RiskAndBlocker(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "risks_and_blockers"
    __table_args__ = (
        CheckConstraint(
            "category IN ('risk', 'blocker')",
            name="valid_risk_category",
        ),

        CheckConstraint(
            "severity IN ('low', 'medium', 'high', 'critical')",
            name="valid_risk_severity",
        ),

        CheckConstraint(
            "status IN ('open', 'mitigated', 'resolved', 'accepted')",
            name="valid_risk_status",
        ),

        CheckConstraint(
            "evidence_timestamp_seconds IS NULL OR evidence_timestamp_seconds >= 0",
            name="non_negative_evidence_timestamp",
        ),
        Index("ix_risks_and_blockers_meeting_id_status", "meeting_id", "status"),
        Index("ix_risks_and_blockers_severity_status", "severity", "status"),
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
    category: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=RiskCategory.RISK.value,
        server_default = RiskCategory.RISK.value,
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=True,
        default=RiskSeverity.MEDIUM.value,
        server_default=RiskSeverity.MEDIUM.value,
        index=True,
    )
    owner_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=RiskStatus.OPEN.value,
        server_default=RiskStatus.OPEN.value,
        index=True,
    )
    mitigation_plan: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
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
    transcript: Mapped["Transcript | None"] = relationship()