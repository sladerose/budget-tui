"""
ReportingService handles data aggregation for budget tracking and financial insights.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Sequence
from uuid import UUID

from sqlalchemy import func, select, and_, or_, case, literal_column
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction, TransactionType
from app.models.transaction_split import TransactionSplit
from app.models.account import Account, AccountType
from app.models.snapshot import AccountSnapshot
from app.schemas.reporting import BudgetVsActual, IncomeVsExpenses, SpendingTrend, NetWorthPoint


class ReportingService:
    """Orchestrates reporting and aggregation operations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_budget_vs_actual(self, month: date) -> list[BudgetVsActual]:
        """
        Calculate budget vs actual spending for all categories in a given month.
        
        Actual spending = Sum(Transaction amount) + Sum(Split amount).
        Only DEBIT transactions (outflows) are counted as "spending".
        """
        # Ensure month is 1st day
        anchor_month = date(month.year, month.month, 1)
        next_month = (anchor_month + timedelta(days=32)).replace(day=1)

        # 1. Get all categories
        categories = self.db.execute(select(Category)).scalars().all()
        
        # 2. Get all budgets for this month
        budgets_stmt = select(Budget).where(Budget.month == anchor_month)
        budgets = {b.category_id: b.amount_cents for b in self.db.execute(budgets_stmt).scalars().all()}

        # 3. Aggregate actual spending
        # We need to handle both direct categorization and splits.
        # This implementation sums Transaction.amount_cents for txns WITH NO SPLITS
        # plus TransactionSplit.amount_cents for all splits.
        
        # Sum of transactions with NO splits
        txns_no_splits_stmt = (
            select(Transaction.category_id, func.sum(Transaction.amount_cents))
            .outerjoin(TransactionSplit, Transaction.id == TransactionSplit.transaction_id)
            .where(
                and_(
                    Transaction.date >= anchor_month,
                    Transaction.date < next_month,
                    Transaction.type == TransactionType.DEBIT,
                    TransactionSplit.id == None,  # Only txns without splits
                    Transaction.category_id != None
                )
            )
            .group_by(Transaction.category_id)
        )
        txns_no_splits = {row[0]: row[1] for row in self.db.execute(txns_no_splits_stmt).all()}

        # Sum of splits
        splits_stmt = (
            select(TransactionSplit.category_id, func.sum(TransactionSplit.amount_cents))
            .join(Transaction, Transaction.id == TransactionSplit.transaction_id)
            .where(
                and_(
                    Transaction.date >= anchor_month,
                    Transaction.date < next_month,
                    Transaction.type == TransactionType.DEBIT
                )
            )
            .group_by(TransactionSplit.category_id)
        )
        splits = {row[0]: row[1] for row in self.db.execute(splits_stmt).all()}

        # 4. Combine results
        results = []
        for cat in categories:
            budget_cents = budgets.get(cat.id, 0)
            actual_cents = txns_no_splits.get(cat.id, 0) + splits.get(cat.id, 0)
            
            # Skip categories with no budget and no activity to keep UI clean
            if budget_cents == 0 and actual_cents == 0:
                continue

            results.append(BudgetVsActual(
                category_id=cat.id,
                category_name=cat.name,
                budget_cents=budget_cents,
                actual_cents=actual_cents,
                variance_cents=budget_cents - actual_cents
            ))
        
        # Sort by actual spending desc
        results.sort(key=lambda x: x.actual_cents, reverse=True)
        return results

    def get_income_vs_expenses(self, month: date) -> IncomeVsExpenses:
        """Calculate total inflows and outflows for a given month."""
        anchor_month = date(month.year, month.month, 1)
        next_month = (anchor_month + timedelta(days=32)).replace(day=1)

        stmt = (
            select(
                Transaction.type,
                func.sum(Transaction.amount_cents)
            )
            .where(
                and_(
                    Transaction.date >= anchor_month,
                    Transaction.date < next_month
                )
            )
            .group_by(Transaction.type)
        )
        
        data = {row[0]: row[1] for row in self.db.execute(stmt).all()}
        
        income = data.get(TransactionType.CREDIT, 0)
        expenses = data.get(TransactionType.DEBIT, 0)
        
        return IncomeVsExpenses(
            month=anchor_month,
            income_cents=income,
            expenses_cents=expenses,
            net_savings_cents=income - expenses
        )

    def get_net_worth_history(self, months: int = 12) -> list[NetWorthPoint]:
        """
        Calculate Net Worth history points.
        For each of the last N months, find the latest snapshot per account.
        """
        results = []
        today = date.today()
        # Start from the first of this month
        current_month = today.replace(day=1)

        for i in range(months):
            # Month to calculate for
            target_month = current_month
            # Find the latest snapshot for each account ≤ end of target month
            end_of_month = (target_month + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            # We need the most recent balance record for each account that is older or equal to end_of_month
            # Using current balances if snapshots are unavailable for v1 (optional)
            # but for historical accuracy, snapshots are better.
            
            # Get latest snapshot per account
            # This SQL finds the latest date per account and then looks up the balance
            latest_dates_subquery = (
                select(
                    AccountSnapshot.account_id,
                    func.max(AccountSnapshot.date).label("max_date")
                )
                .where(AccountSnapshot.date <= end_of_month)
                .group_by(AccountSnapshot.account_id)
                .subquery()
            )
            
            snapshots_stmt = (
                select(Account.type, func.sum(AccountSnapshot.balance_cents))
                .join(Account, Account.id == AccountSnapshot.account_id)
                .join(
                    latest_dates_subquery,
                    and_(
                        AccountSnapshot.account_id == latest_dates_subquery.c.account_id,
                        AccountSnapshot.date == latest_dates_subquery.c.max_date
                    )
                )
                .group_by(Account.type)
            )
            
            balances = {row[0]: row[1] for row in self.db.execute(snapshots_stmt).all()}
            
            assets = balances.get(AccountType.CHEQUE, 0) + balances.get(AccountType.SAVINGS, 0)
            liabilities = balances.get(AccountType.LOAN, 0)
            
            results.append(NetWorthPoint(
                month=target_month,
                assets_cents=assets,
                liabilities_cents=liabilities,
                net_worth_cents=assets - liabilities
            ))
            
            # Step back one month
            current_month = (current_month - timedelta(days=1)).replace(day=1)

        # Reverse to get chronological order
        results.reverse()
        return results

    def get_spending_trends(self, category_id: UUID, months: int = 6) -> list[SpendingTrend]:
        """Calculate monthly spending totals for a category over time."""
        results = []
        today = date.today()
        current_month = today.replace(day=1)

        for i in range(months):
            anchor_month = current_month
            next_month = (anchor_month + timedelta(days=32)).replace(day=1)
            
            # Aggregated spend for this category and month
            # (Matches logic in get_budget_vs_actual)
            
            txn_sum = self.db.execute(
                select(func.sum(Transaction.amount_cents))
                .outerjoin(TransactionSplit, Transaction.id == TransactionSplit.transaction_id)
                .where(
                    and_(
                        Transaction.date >= anchor_month,
                        Transaction.date < next_month,
                        Transaction.type == TransactionType.DEBIT,
                        Transaction.category_id == category_id,
                        TransactionSplit.id == None
                    )
                )
            ).scalar() or 0
            
            split_sum = self.db.execute(
                select(func.sum(TransactionSplit.amount_cents))
                .join(Transaction, Transaction.id == TransactionSplit.transaction_id)
                .where(
                    and_(
                        Transaction.date >= anchor_month,
                        Transaction.date < next_month,
                        Transaction.type == TransactionType.DEBIT,
                        TransactionSplit.category_id == category_id
                    )
                )
            ).scalar() or 0
            
            results.append(SpendingTrend(
                month=anchor_month,
                amount_cents=txn_sum + split_sum
            ))
            
            current_month = (current_month - timedelta(days=1)).replace(day=1)

        results.reverse()
        return results
    def get_cash_flow_history(self, months: int = 12) -> list[IncomeVsExpenses]:
        """
        Calculate historical income vs expenses for the last N months.
        """
        results = []
        today = date.today()
        # Start from the first of this month
        current_month = today.replace(day=1)

        for i in range(months):
            results.append(self.get_income_vs_expenses(current_month))
            # Step back one month
            current_month = (current_month - timedelta(days=1)).replace(day=1)

        # Reverse to get chronological order
        results.reverse()
        return results
