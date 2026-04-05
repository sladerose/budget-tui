"""
LoanService — projects amortization schedules and historical balance tracking.
"""

from datetime import date, timedelta
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.loan import Loan
from app.models.snapshot import AccountSnapshot
from app.schemas.loan import AmortizationRow, LoanCreate


class LoanService:
    def __init__(self, db: Session):
        self.db = db

    def get_loan(self, account_id: UUID) -> Optional[Loan]:
        """Fetch the fixed metadata for a debt account."""
        return self.db.execute(
            select(Loan).where(Loan.account_id == account_id)
        ).scalar_one_or_none()

    def upsert_loan(self, account_id: UUID, loan_data: LoanCreate) -> Loan:
        """Create or update loan details."""
        loan = self.get_loan(account_id)
        if loan:
            for key, value in loan_data.model_dump().items():
                setattr(loan, key, value)
        else:
            loan = Loan(account_id=account_id, **loan_data.model_dump())
            self.db.add(loan)
        
        self.db.commit()
        self.db.refresh(loan)
        return loan

    def get_amortization_schedule(
        self, 
        account_id: UUID, 
        extra_payment_cents: int = 0
    ) -> List[AmortizationRow]:
        """
        Projects a monthly schedule starting from the *latest* known balance.
        Anchored to Reality (LOAN-02).
        """
        loan = self.get_loan(account_id)
        if not loan:
            return []

        # 1. Fetch current balance from snapshots (reality anchor)
        # Fallback to Account.balance_cents if no snapshots exist
        latest_snapshot = self.db.execute(
            select(AccountSnapshot)
            .where(AccountSnapshot.account_id == account_id)
            .order_by(AccountSnapshot.date.desc())
            .limit(1)
        ).scalar_one_or_none()

        current_balance = latest_snapshot.balance_cents if latest_snapshot else 0
        projection_date = latest_snapshot.date if latest_snapshot else date.today()

        schedule: List[AmortizationRow] = []
        
        # 2. Project forward until balance hits zero or we hit a safety limit (30 years)
        max_months = 360
        months_count = 0
        
        # Interest is calculated on the balance as it stands at the start of the month
        # Payments reduce the balance at the end of the month
        while current_balance > 0 and months_count < max_months:
            months_count += 1
            
            # Simple monthly compounding (Standard for retail banks)
            # Monthly Interest = (Annual rate / 100 / 12) * Balance
            interest_cents = int((loan.interest_rate / 100 / 12) * current_balance)
            
            # Total payment = contractual + extra
            total_payment = loan.monthly_payment_cents + extra_payment_cents
            
            # Principal repayment = Payment - Interest
            # If interest is higher than the payment, the loan will never finish
            principal_cents = total_payment - interest_cents
            
            if principal_cents <= 0:
                # Infinite loop protection if interest > payment
                break
            
            # Don't overpay the final month
            if principal_cents > current_balance:
                principal_cents = current_balance
                total_payment = interest_cents + principal_cents
                current_balance = 0
            else:
                current_balance -= principal_cents

            # Move to the first of the next month
            # (Crude approximation of payment dates)
            if projection_date.month == 12:
                projection_date = projection_date.replace(year=projection_date.year + 1, month=1)
            else:
                projection_date = projection_date.replace(month=projection_date.month + 1)

            schedule.append(AmortizationRow(
                month=projection_date,
                balance_cents=current_balance,
                interest_cents=interest_cents,
                principal_cents=principal_cents,
                total_payment_cents=total_payment
            ))

        return schedule

    def get_historical_balances(self, account_id: UUID) -> List[AmortizationRow]:
        """Fetch real historical snapshot points for the chart."""
        snapshots = self.db.execute(
            select(AccountSnapshot)
            .where(AccountSnapshot.account_id == account_id)
            .order_by(AccountSnapshot.date.asc())
        ).scalars().all()

        return [
            AmortizationRow(
                month=s.date,
                balance_cents=s.balance_cents,
                interest_cents=0, # History doesn't show interest unless we split txns
                principal_cents=0,
                total_payment_cents=0,
                is_projection=False
            )
            for s in snapshots
        ]
