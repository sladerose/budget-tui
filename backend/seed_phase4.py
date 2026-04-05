"""
Seed script for Phase 4: Budgeting and Reporting.
Populates history for the last 3 months to verify charts and aggregations.
"""

import uuid
from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.account import Account, AccountType
from app.models.category import Category
from app.models.transaction import Transaction, TransactionType
from app.models.budget import Budget
from app.models.snapshot import AccountSnapshot
from app.models.import_batch import ImportBatch


def seed():
    db: Session = SessionLocal()
    try:
        # Clear existing data for a clean slate
        db.query(AccountSnapshot).delete()
        db.query(Budget).delete()
        db.query(Transaction).delete()
        db.query(ImportBatch).delete()
        db.query(Category).delete()
        db.query(Account).delete()
        db.commit()

        # 1. Create Accounts
        cheque = Account(
            id=uuid.uuid4(),
            name="Main Cheque",
            type=AccountType.CHEQUE,
            institution="Bank A",
            balance_cents=500000, # R5000
        )
        savings = Account(
            id=uuid.uuid4(),
            name="Emergency Fund",
            type=AccountType.SAVINGS,
            institution="Bank B",
            balance_cents=2000000, # R20000
        )
        loan = Account(
            id=uuid.uuid4(),
            name="Car Loan",
            type=AccountType.LOAN,
            institution="Finance C",
            balance_cents=15000000, # R150000
        )
        db.add_all([cheque, savings, loan])
        db.flush()

        # 2. Create Categories
        categories = {
            "Groceries": Category(id=uuid.uuid4(), name="Groceries"),
            "Fuel": Category(id=uuid.uuid4(), name="Fuel"),
            "Rent": Category(id=uuid.uuid4(), name="Rent"),
            "Salary": Category(id=uuid.uuid4(), name="Salary"),
            "Entertainment": Category(id=uuid.uuid4(), name="Entertainment"),
        }
        db.add_all(categories.values())
        db.flush()

        # 3. Create Import Batch
        batch = ImportBatch(id=uuid.uuid4(), account_id=cheque.id, filename="seed.pdf")
        db.add(batch)
        db.flush()

        # 4. Generate data for last 3 months
        today = date.today()
        for i in range(3):
            # Month start
            month_date = (today - timedelta(days=i*30)).replace(day=1)
            
            # --- Budgets ---
            db.add(Budget(category_id=categories["Groceries"].id, month=month_date, amount_cents=400000)) # R4000
            db.add(Budget(category_id=categories["Fuel"].id, month=month_date, amount_cents=200000)) # R2000
            db.add(Budget(category_id=categories["Entertainment"].id, month=month_date, amount_cents=150000)) # R1500

            # --- Snapshots (end of month) ---
            # Assets growing, Liability shrinking
            db.add(AccountSnapshot(account_id=cheque.id, date=month_date, balance_cents=500000 + (3-i)*100000))
            db.add(AccountSnapshot(account_id=savings.id, date=month_date, balance_cents=2000000 + (3-i)*50000))
            db.add(AccountSnapshot(account_id=loan.id, date=month_date, balance_cents=15000000 - (3-i)*200000))

            # --- Transactions (Spending) ---
            # Groceries (Under budget)
            db.add(Transaction(
                account_id=cheque.id, batch_id=batch.id, date=month_date + timedelta(days=5),
                description="Supermarket", amount_cents=350000, type=TransactionType.DEBIT,
                original_description="Supermarket", original_amount_cents=350000,
                dedup_hash=f"seed_groc_{i}", category_id=categories["Groceries"].id
            ))
            # Fuel (Over budget)
            db.add(Transaction(
                account_id=cheque.id, batch_id=batch.id, date=month_date + timedelta(days=10),
                description="Gas Station", amount_cents=250000, type=TransactionType.DEBIT,
                original_description="Gas Station", original_amount_cents=250000,
                dedup_hash=f"seed_fuel_{i}", category_id=categories["Fuel"].id
            ))
            # Salary (Income)
            db.add(Transaction(
                account_id=cheque.id, batch_id=batch.id, date=month_date + timedelta(days=25),
                description="Company Ltd", amount_cents=3000000, type=TransactionType.CREDIT,
                original_description="Company Ltd", original_amount_cents=3000000,
                dedup_hash=f"seed_sal_{i}", category_id=categories["Salary"].id
            ))

        db.commit()
        print("Phase 4 seed data created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
