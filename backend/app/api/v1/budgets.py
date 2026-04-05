"""
FastAPI router for monthly budget management.
"""

from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.budget import BudgetRead, BudgetUpdate
from app.services.budget_service import BudgetService

router = APIRouter(prefix="/api/v1/budgets", tags=["budgets"])


@router.get("/", response_model=list[BudgetRead])
def list_budgets(
    month: date = Query(..., description="Target month (e.g. 2025-03-01)"),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[BudgetRead]:
    """List all category budgets for the specified month."""
    budgets = BudgetService(db).list_by_month(month)
    return [BudgetRead.model_validate(b) for b in budgets]


@router.put("/", response_model=BudgetRead)
def upsert_budget(
    data: BudgetUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> BudgetRead:
    """Create or update a monthly budget entry."""
    budget = BudgetService(db).upsert(data)
    return BudgetRead.model_validate(budget)
