import uuid
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting

class ProcessingJobType(StrEnum):
    TRANSCRIPTION = "transcription"
    ANALYSIS = "analysis"
    FULL_PIPELINE = "full_pipeline"

class ProcessingJobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "cancelled"

class ProcessingJob(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "processing_jobs"
    __table_args__ = (
        CheckConstraint(
            "job_type IN('transcription', 'analysis', 'full_pipeline')",
            name="valid_processing_job_type",
        ),
        CheckConstraint(
            "status IN('queued', 'running', 'completed', 'failed', 'cancelled')",
            name="valid_processing_job_status",
        ),
        CheckConstraint(
            "attempt_number >= 1",
            name="positive_attempt_number",
        ),
        CheckConstraint(
            "completed_at IS NULL OR started_at IS NULL OR completed_at >= started_at",
            name="valid_job_timestamps",
        ),
        Index("ix_processing_jobs_meeting_id_status", "meeting_id", "status"),
        Index("ix_processing_jobs_meeting_created_at", "meeting_id", "created_at"),
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    job_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="ProcessingJobStatus.QUEUED.value",
        server_default=ProcessingJobStatus.QUEUED.value,
        index=True,
    )
    attempt_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    provider: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    model_name: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    job_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),

    )

    meeting: Mapped["Meeting"] = relationship()