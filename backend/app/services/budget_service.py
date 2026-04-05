"""
BudgetService handles monthly category budget operations.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING
from sqlalchemy.orm import Session

from app.repository.budget_repo import BudgetRepository
from app.models.budget import Budget

if TYPE_CHECKING:
    from app.schemas.budget import BudgetUpdate


class BudgetService:
    """Orchestrates budget operations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = BudgetRepository(db)

    def list_by_month(self, month: date) -> list[Budget]:
        """List all budgets for a specific month (1st of month)."""
        # Ensure month is 1st day
        anchor_month = date(month.year, month.month, 1)
        return list(self.repo.list_by_month(anchor_month))

    def upsert(self, data: BudgetUpdate) -> Budget:
        """Create or update a monthly budget."""
        # Ensure month is 1st day (D-15)
        anchor_month = date(data.month.year, data.month.month, 1)
        
        budget = self.repo.upsert(
            category_id=data.category_id,
            month=anchor_month,
            amount_cents=data.amount_cents
        )
        
        self.db.commit()
        self.db.refresh(budget)
        return budget
