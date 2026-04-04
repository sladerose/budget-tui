"""
TransactionService handles business logic for listing, filtering, 
and categorising financial transactions.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import Session, joinedload

from app.models.transaction import Transaction

if TYPE_CHECKING:
    from app.schemas.transaction import TransactionUpdate


class TransactionService:
    """Orchestrates transaction operations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list(
        self,
        *,
        account_id: uuid.UUID | None = None,
        category_id: uuid.UUID | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Transaction]:
        """List transactions with rich filtering and pagination."""
        query = select(Transaction).options(joinedload(Transaction.splits))

        filters = []
        if account_id:
            filters.append(Transaction.account_id == account_id)
        if category_id:
            filters.append(Transaction.category_id == category_id)
        if start_date:
            filters.append(Transaction.date >= start_date)
        if end_date:
            filters.append(Transaction.date <= end_date)
        if search:
            query = query.filter(
                or_(
                    Transaction.description.ilike(f"%{search}%"),
                    Transaction.original_description.ilike(f"%{search}%"),
                )
            )

        if filters:
            query = query.where(and_(*filters))

        query = query.order_by(desc(Transaction.date)).offset(offset).limit(limit)
        
        return list(self.db.scalars(query).unique().all())

    def patch(self, transaction_id: uuid.UUID, data: TransactionUpdate) -> Transaction:
        """Update transaction metadata (e.g. manually categorise)."""
        transaction = self.db.get(Transaction, transaction_id)
        if not transaction:
            raise ValueError(f"Transaction {transaction_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(transaction, field, value)

        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction
