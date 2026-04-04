"""
Transaction model — a single financial transaction parsed from a bank statement.

Design constraints (from D-08, D-14, PITFALLS.md):
  - amount_cents: Integer only, never float
  - original_description / original_amount_cents: immutable copy from raw PDF
  - dedup_hash: SHA-256 of (account_id, date, amount_cents, description) — unique index
  - batch_id: FK to ImportBatch for full audit trail
"""

from __future__ import annotations

import enum
import uuid

from sqlalchemy import Date, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.db.base_class import Base, SoftDeleteMixin, TimestampMixin, uuid_pk


class TransactionType(str, enum.Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"


class Transaction(Base, TimestampMixin, SoftDeleteMixin):
    """A financial transaction linked to an account and import batch."""

    id: Mapped[uuid_pk]

    # --- Relationships ---
    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("account.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    batch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("import_batch.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # --- Core fields ---
    date: Mapped[Date] = mapped_column(Date, nullable=False, index=True)
    description: Mapped[str] = mapped_column(String(1024), nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    type: Mapped[TransactionType] = mapped_column(nullable=False)

    # --- Original / immutable PDF fields (D-08) ---
    original_description: Mapped[str] = mapped_column(String(1024), nullable=False)
    original_amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)

    # --- Deduplication (unique index enforced at DB level) ---
    dedup_hash: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True, index=True
    )

    category_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("category.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # --- Relationships ---
    splits: Mapped[list["TransactionSplit"]] = relationship(
        back_populates="transaction", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("dedup_hash", name="uq_transaction_dedup_hash"),
    )
