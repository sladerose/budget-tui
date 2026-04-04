"""
Budget model — a monthly spending target for a category.

month is stored as a Date (always the 1st of the target month) so it
can be indexed and compared easily without string parsing.
"""

import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from app.db.base_class import Base, TimestampMixin, uuid_pk


class Budget(Base, TimestampMixin):
    """Monthly budget target for a spending category."""

    id: Mapped[uuid_pk]

    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("category.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Store as integer cents — no floats (D-14)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)

    # First day of the target month, e.g. 2025-03-01
    month: Mapped[date] = mapped_column(Date, nullable=False, index=True)
