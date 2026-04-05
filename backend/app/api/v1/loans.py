"""
FastAPI router for Loan management and projections.
"""

from uuid import UUID
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.loan_service import LoanService
from app.schemas.loan import AmortizationRow, LoanCreate, LoanRead


router = APIRouter()


@router.get("/{account_id}", response_model=LoanRead)
def get_loan_details(account_id: UUID, db: Session = Depends(get_db)):
    """Fetch loan metadata for a specific debt account."""
    service = LoanService(db)
    loan = service.get_loan(account_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan metadata not found for this account")
    return loan


@router.put("/{account_id}", response_model=LoanRead)
def upsert_loan_details(
    account_id: UUID, 
    loan_data: LoanCreate, 
    db: Session = Depends(get_db)
):
    """Create or update loan metadata (rate, payment, etc.)."""
    service = LoanService(db)
    return service.upsert_loan(account_id, loan_data)


@router.get("/{account_id}/schedule", response_model=List[AmortizationRow])
def get_loan_schedule(
    account_id: UUID, 
    extra_payment_cents: int = 0,
    db: Session = Depends(get_db)
):
    """
    Returns the combined historical snapshots and projected future schedule 
    for a loan account.
    """
    service = LoanService(db)
    
    # 1. Get history (real snapshots)
    history = service.get_historical_balances(account_id)
    
    # 2. Get projection (amortization math)
    projection = service.get_amortization_schedule(account_id, extra_payment_cents)
    
    return history + projection
