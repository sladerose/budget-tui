"""
CategoryRule model — a regex/substring pattern that maps transaction descriptions
to a category automatically.

Rules are soft-deleted so history of applied rules is preserved.
"""

import uuid

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from app.db.base_class import Base, SoftDeleteMixin, TimestampMixin, uuid_pk


class CategoryRule(Base, TimestampMixin, SoftDeleteMixin):
    """A pattern-based rule for automatic transaction categorisation."""

    id: Mapped[uuid_pk]

    # Regex or substring pattern matched against transaction description
    pattern: Mapped[str] = mapped_column(String(512), nullable=False)

    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("category.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Lower number = higher priority when multiple rules match
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
