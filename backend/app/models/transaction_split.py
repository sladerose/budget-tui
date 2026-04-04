"""
TransactionSplit model — allows a single transaction to be subdivided into multiple 
categories (e.g. Loan Repayment -> Interest + Principal).
"""

from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.db.base_class import Base, SoftDeleteMixin, TimestampMixin, uuid_pk


class TransactionSplit(Base, TimestampMixin, SoftDeleteMixin):
    """A portion of a transaction assigned to a specific category."""

    id: Mapped[uuid_pk]

    transaction_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("transaction.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("category.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    memo: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # --- Relationships ---
    transaction: Mapped["Transaction"] = relationship(back_populates="splits")
    category: Mapped["Category"] = relationship()
