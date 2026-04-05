"""
TransactionSplitService handles CRUD for transaction splits (interest/principal).
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.transaction_split import TransactionSplit

if TYPE_CHECKING:
    from app.schemas.transaction_split import TransactionSplitCreate


class TransactionSplitService:
    """Orchestrates transaction split operations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_transaction(self, transaction_id: UUID) -> list[TransactionSplit]:
        """List all active splits for a specific transaction."""
        query = select(TransactionSplit).where(
            TransactionSplit.transaction_id == transaction_id
        )
        return list(self.db.scalars(query).all())

    def replace_all(
        self, transaction_id: UUID, splits_data: list[TransactionSplitCreate]
    ) -> list[TransactionSplit]:
        """
        Atomically replace all splits for a transaction with a new set.
        Validates that the sum of splits equals the absolute transaction amount.
        """
        transaction = self.db.get(Transaction, transaction_id)
        if not transaction:
            raise ValueError(f"Transaction not found: {transaction_id}")

        # Validate sum matches transaction amount (absolute cents)
        total_splits = sum(s.amount_cents for s in splits_data)
        target_amount = abs(transaction.amount_cents)

        if total_splits != target_amount:
            raise ValueError(
                f"Splits must sum to {target_amount} (got {total_splits})"
            )

        # Soft-delete existing splits
        existing_splits = self.list_for_transaction(transaction_id)
        for s in existing_splits:
            s.deleted_at = func.now()

        # Create new splits
        new_splits = []
        for s_data in splits_data:
            split = TransactionSplit(
                transaction_id=transaction_id,
                category_id=s_data.category_id,
                amount_cents=s_data.amount_cents,
                memo=s_data.memo,
            )
            new_splits.append(split)

        self.db.add_all(new_splits)
        self.db.commit()
        
        # Refresh each to get IDs etc.
        for s in new_splits:
            self.db.refresh(s)

        return new_splits

    def delete(self, transaction_id: UUID, split_id: UUID) -> None:
        """Soft-delete a specific split."""
        query = (
            select(TransactionSplit)
            .where(TransactionSplit.id == split_id)
            .where(TransactionSplit.transaction_id == transaction_id)
        )
        split = self.db.scalar(query)
        if not split:
            raise ValueError(f"Split not found: {split_id}")

        split.deleted_at = func.now()
        self.db.commit()
