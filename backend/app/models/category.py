"""
Category model — a named spending category (e.g. "Groceries", "Fuel").

Categories are soft-deleted so historic transaction references remain valid.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base, SoftDeleteMixin, TimestampMixin, uuid_pk


class Category(Base, TimestampMixin, SoftDeleteMixin):
    """A user-defined or system spending category."""

    id: Mapped[uuid_pk]
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
