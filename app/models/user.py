# Imports Python's built-in string-backed enumeration class
from enum import StrEnum

# CheckConstraint — Defines a SQL CHECK (...) rule enforced directly by PostgreSQL on every INSERT and UPDATE
from sqlalchemy import Boolean, CheckConstraint, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class UserRole(StrEnum):
    USER = "user"
    ADMIN = "admin"

class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __tableargs__ = (
        CheckConstraint("role IN ('user', 'admin')", name="valid_user_role")
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique = True,
        index = True,
        nullable = False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    full_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=UserRole.USER.value,
        server_default = UserRole.USER.value,
    )

# is_active: Mapped[bool] = Soft-disable flag so an admin can deactivate a user without deleting their meeting history
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable = False,
        default=True,
        server_default=text("true")
    )
