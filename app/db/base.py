# uuid =  Python's built-in standard library module for generating Universally Unique Identifiers
import uuid
from datetime import datetime

# MetaData = Container object that holds the schema definitions (tables, columns, constraints) for your entire database
# func — SQLAlchemy's SQL function generator. Writing func.now() does not run Python's clock; it compiles into the SQL expression NOW(), which executes inside PostgreSQL
from sqlalchemy import DateTime, MetaData, func

# DeclerativeBase = The SQLAlchemy 2.x base class that turns normal Python classes into database-mapped ORM models
# Mapped = A generic type hint wrapper and It tells both SQLAlchemy and your editor (VS Code/Pylance) what Python type a column holds when you access it on an instance
# mapped_column = The SQLAlchemy 2.x function used to configure a column's database-level properties (SQL type, primary key, nullability, defaults, indexes)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# from sqlalchemy.dialects.postgresql import UUID — Imports PostgreSQL's native UUID column type.
from sqlalchemy.dialects.postgresql import UUID

NAMING_CONVENTION: dict[str, str] = {
    # ix = index, uq = Unique, ck = Check Constrain, fk = Foreign Key, pk = Primary Key

    "ix":  "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

class UUIDPrimaryKeyMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid = True),
        primary_key=True,
        default=uuid.uuid4,
    )

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    