"""
TransactionRepository — write operations for the Transaction model.

Deduplication is enforced at the database level (unique index on dedup_hash).
Callers should catch sqlalchemy.exc.IntegrityError to skip duplicate rows.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.adapters.base import ParsedTransaction
from app.models.transaction import Transaction, TransactionType


class TransactionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        account_id: UUID,
        batch_id: UUID,
        txn: ParsedTransaction,
        dedup_hash: str,
    ) -> Transaction:
        """
        Insert a Transaction row.

        The caller is responsible for wrapping this in a savepoint
        (db.begin_nested()) and catching IntegrityError to skip duplicates.
        """
        transaction = Transaction(
            account_id=account_id,
            batch_id=batch_id,
            date=txn.date,
            description=txn.description,
            amount_cents=txn.amount_cents,
            type=TransactionType[txn.type],
            original_description=txn.original_description,
            original_amount_cents=txn.original_amount_cents,
            dedup_hash=dedup_hash,
        )
        self.db.add(transaction)
        self.db.flush()
        return transaction
