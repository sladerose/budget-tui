"""
Pydantic schemas for the Loan resource.
"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LoanBase(BaseModel):
    interest_rate: float = Field(..., description="Annual nominal interest rate (e.g. 11.25)")
    initial_principal_cents: int = Field(..., description="Original loan amount in cents")
    start_date: date = Field(..., description="Loan origin date")
    term_months: int = Field(..., description="Original term duration")
    monthly_payment_cents: int = Field(..., description="Fixed monthly contractual payment")


class LoanCreate(LoanBase):
    pass


class LoanRead(LoanBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    account_id: UUID


class AmortizationRow(BaseModel):
    """A single month in a projected amortization schedule."""
    month: date
    balance_cents: int
    interest_cents: int
    principal_cents: int
    total_payment_cents: int
    is_projection: bool = True


class LoanSummary(BaseModel):
    """Summary metrics for a loan."""
    current_balance_cents: int
    projected_payoff_date: date | None = None
    total_interest_remaining_cents: int
    months_remaining: int
