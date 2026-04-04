"""
SQLAlchemy declarative base, type annotations, and shared mixins.

All models inherit from Base and apply mixins as appropriate:
  - TimestampMixin: created_at / updated_at on every table
  - SoftDeleteMixin: deleted_at for recoverable deletes on critical tables
"""

import re
import uuid
from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column
from sqlalchemy.types import Uuid


# ---------------------------------------------------------------------------
# Annotated primary-key type
# ---------------------------------------------------------------------------

uuid_pk = Annotated[
    uuid.UUID,
    mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        insert_default=uuid.uuid4,
    ),
]


# ---------------------------------------------------------------------------
# Declarative base
# ---------------------------------------------------------------------------


def _camel_to_snake(name: str) -> str:
    """Convert CamelCase class name to snake_case table name."""
    # Insert underscore before uppercase letters that follow lowercase letters
    # or before uppercase letters followed by lowercase (e.g. HTTPSResponse -> https_response)
    s1 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z\d])([A-Z])", r"\1_\2", s1).lower()


class Base(DeclarativeBase):
    """Project-wide declarative base with automatic snake_case table naming."""

    @declared_attr.directive
    @classmethod
    def __tablename__(cls) -> str:  # type: ignore[override]
        return _camel_to_snake(cls.__name__)


# ---------------------------------------------------------------------------
# Mixins
# ---------------------------------------------------------------------------


class TimestampMixin:
    """Adds created_at and updated_at columns to a model."""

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


class SoftDeleteMixin:
    """Adds a deleted_at column that, when set, marks a row as soft-deleted."""

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
    )
