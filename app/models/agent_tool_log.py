import uuid
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.chat_message import ChatMessage
    from app.models.chat_session import ChatSession


class ToolExecutionStatus(StrEnum):
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"


class AgentToolLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "agent_tool_logs"
    __table_args__ = (
        CheckConstraint("status IN ('success', 'error', 'timeout')",
        name="valid_tool_execution_status",
        ),
        CheckConstraint(
            "latency_ms IS NULL OR latency_ms >= 0",
            name="non_negative_latency_ms",
        ),
        Index(
            "ix_agent_tools_logs_session_id_created_at",
            "chat_session_id",
            "created_at",
        ),
        Index(
            "ix_agent_tool_logs_tool_name_status",
            "tool_name",
            "status",
        ),
    )

    chat_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chat_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    chat_message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chat_messages.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    tool_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    input_args: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    output_payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=True,
        default = ToolExecutionStatus.SUCCESS.value,
        server_default = ToolExecutionStatus.SUCCESS.value,
    )

    latency_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    error_message: Mapped[str| None] = mapped_column(
        Text,
        nullable=True,
    )

    chat_session: Mapped["ChatSession"] = relationship()
    chat_message: Mapped["ChatMessage | None"] = relationship()
    
