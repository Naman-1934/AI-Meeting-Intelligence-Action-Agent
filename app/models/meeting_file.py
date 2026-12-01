import uuid
from typing import TYPE_CHECKING

# Check Contraint = . Whenever you insert or update a row, the database evaluates the condition; if it evaluates to FALSE, the operation is blocked and an error is raised
from sqlalchemy import BigInteger, CheckConstraint, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting


class MeetingFile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "meeting_files"
    __table_args__ = (
        CheckConstraint("file_size_bytes > 0", name="positive_file_size"),
        CheckConstraint(
            "duration_seconds IS NULL OR duration__seconds >= 0",
            name="non_negative_duration",
        ),
    )

# Mapped[uuid.UUID] = mapped_column() = Yes, exactly! In your database, it creates a text/string column (like VARCHAR or TEXT) that cannot be empty (NOT NULL)
    meeting_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid = True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    stored_filename:Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    storage_path: Mapped[str] = mapped_column(
        String(500),
        unique=True,
        nullable=False,
    )

    content_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    file_size_bytes: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    sha256_checksum: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    meeting: Mapped["Meeting | None"] = relationship()
    meeting_file: Mapped["MeetingFile | None"] = relationship()