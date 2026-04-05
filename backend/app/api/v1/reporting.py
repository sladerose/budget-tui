"""
FastAPI router for financial reporting and aggregation.
"""

from __future__ import annotations

import uuid
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.reporting import BudgetVsActual, IncomeVsExpenses, SpendingTrend, NetWorthPoint
from app.services.reporting_service import ReportingService

router = APIRouter(prefix="/api/v1/reporting", tags=["reporting"])


@router.get("/budget-vs-actual", response_model=list[BudgetVsActual])
def get_budget_vs_actual(
    month: date = Query(..., description="Target month (e.g. 2025-03-01)"),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[BudgetVsActual]:
    """Get aggregated spending vs budget for all categories in a month."""
    return ReportingService(db).get_budget_vs_actual(month)


@router.get("/income-vs-expenses", response_model=IncomeVsExpenses)
def get_income_vs_expenses(
    month: date = Query(..., description="Target month (e.g. 2025-03-01)"),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> IncomeVsExpenses:
    """Get total inflows and outflows for a month."""
    return ReportingService(db).get_income_vs_expenses(month)


@router.get("/spending-trends", response_model=list[SpendingTrend])
def get_spending_trends(
    category_id: uuid.UUID = Query(..., description="Target category"),
    months: int = Query(6, ge=1, le=24, description="Number of months to include"),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[SpendingTrend]:
    """Get monthly spending totals for a category over time."""
    return ReportingService(db).get_spending_trends(category_id, months)


@router.get("/net-worth-history", response_model=list[NetWorthPoint])
def get_net_worth_history(
    months: int = Query(12, ge=1, le=60, description="Number of months to include"),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[NetWorthPoint]:
    """Get historical net worth snapshots (Assets - Liabilities)."""
    return ReportingService(db).get_net_worth_history(months)


@router.get("/cash-flow-history", response_model=list[IncomeVsExpenses])
def get_cash_flow_history(
    months: int = Query(12, ge=1, le=24, description="Number of months to include"),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[IncomeVsExpenses]:
    """Get historical income vs expenses summary over time."""
    return ReportingService(db).get_cash_flow_history(months)
