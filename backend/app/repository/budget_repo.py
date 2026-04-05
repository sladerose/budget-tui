"""
BudgetRepository - operations for the Budget model.
"""

from __future__ import annotations

from datetime import date
from uuid import UUID
from typing import Sequence

from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from app.models.budget import Budget


class BudgetRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_month(self, month: date) -> Sequence[Budget]:
        """Return all budgets for a specific month (1st of month)."""
        stmt = select(Budget).where(Budget.month == month)
        return self.db.execute(stmt).scalars().all()

    def get_by_category_and_month(self, category_id: UUID, month: date) -> Budget | None:
        """Find a specific budget entry."""
        stmt = select(Budget).where(
            and_(Budget.category_id == category_id, Budget.month == month)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def upsert(self, category_id: UUID, month: date, amount_cents: int) -> Budget:
        """Create or update a budget entry for a specific category and month."""
        budget = self.get_by_category_and_month(category_id, month)
        if budget:
            budget.amount_cents = amount_cents
        else:
            budget = Budget(
                category_id=category_id,
                month=month,
                amount_cents=amount_cents
            )
            self.db.add(budget)
        
        self.db.flush()
        return budget

    def delete(self, budget_id: UUID) -> bool:
        """Delete a budget entry."""
        budget = self.db.get(Budget, budget_id)
        if budget:
            self.db.delete(budget)
            self.db.flush()
            return True
        return False
