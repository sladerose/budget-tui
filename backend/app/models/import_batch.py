"""
ImportBatch model — tracks each PDF file import for a full audit trail.

Each Transaction references the ImportBatch that produced it, so any
data quality issue can be traced back to the exact source file.
"""

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from app.db.base_class import Base, TimestampMixin, uuid_pk


class ImportBatch(Base, TimestampMixin):
    """Represents one PDF file import event."""

    id: Mapped[uuid_pk]

    file_name: Mapped[str] = mapped_column(String(512), nullable=False)
    # SHA-256 of raw file bytes — prevents double-importing the same PDF
    file_hash: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True, index=True
    )

    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("account.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    import_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Statement period — extracted from PDF header
    period_start: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    period_end: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
