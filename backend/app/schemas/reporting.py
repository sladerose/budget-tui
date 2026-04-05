"""
Pydantic schemas for Reporting.
"""

from datetime import date
from uuid import UUID
from pydantic import BaseModel


class BudgetVsActual(BaseModel):
    category_id: UUID
    category_name: str
    budget_cents: int
    actual_cents: int
    variance_cents: int


class IncomeVsExpenses(BaseModel):
    month: date
    income_cents: int
    expenses_cents: int
    net_savings_cents: int


class SpendingTrend(BaseModel):
    month: date
    amount_cents: int


class NetWorthPoint(BaseModel):
    month: date
    assets_cents: int
    liabilities_cents: int
    net_worth_cents: int
