"""
Quick verification of ReportingService logic.
"""

from datetime import date
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.reporting_service import ReportingService


def verify():
    db: Session = SessionLocal()
    try:
        service = ReportingService(db)
        
        # 1. Check current month income/expenses
        # (This will be empty if seed failed, but we want to see if it even runs)
        month = date.today().replace(day=1)
        data = service.get_income_vs_expenses(month)
        print(f"Income vs Expenses ({month}): {data}")
        
        # 2. Check budget-vs-actual
        bva = service.get_budget_vs_actual(month)
        print(f"Budget vs Actual entries: {len(bva)}")
        
        # 3. Check net worth history
        nwh = service.get_net_worth_history(6)
        print(f"Net Worth History points: {len(nwh)}")
        
        print("\nReportingService logic verification complete (no crashes).")

    except Exception as e:
        print(f"Verification failed with error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    verify()
