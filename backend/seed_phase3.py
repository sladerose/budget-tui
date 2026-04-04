"""
Seed data for Phase 3 testing:
1 Account, 1 ImportBatch, 3 Categories, 5 Transactions.

Drops and recreates all tables so the schema always matches models.
"""
import uuid
from datetime import date, datetime, timezone

# Import Base (which triggers all model registrations) + engine
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.account import Account, AccountType
from app.models.category import Category
from app.models.import_batch import ImportBatch
from app.models.transaction import Transaction, TransactionType


def seed():
    # Recreate all tables from current model definitions
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # 1. Create a Test Account
    account = Account(
        id=uuid.uuid4(),
        name="FNB Premier Current",
        type=AccountType.CHEQUE,
        institution="FNB",
        balance_cents=500000,  # R5,000.00
    )
    db.add(account)
    db.flush()

    # 2. Create a dummy ImportBatch (required FK for transactions)
    batch = ImportBatch(
        id=uuid.uuid4(),
        file_name="seed_phase3.pdf",
        file_hash="seed_" + uuid.uuid4().hex[:58],
        account_id=account.id,
        import_date=datetime.now(timezone.utc),
    )
    db.add(batch)
    db.flush()

    # 3. Create Categories
    groceries = Category(id=uuid.uuid4(), name="Groceries")
    rent = Category(id=uuid.uuid4(), name="Rent")
    salary = Category(id=uuid.uuid4(), name="Salary")
    db.add_all([groceries, rent, salary])
    db.flush()

    # 4. Create Transactions
    txns = [
        ("Checkers Hyper",    45050,   TransactionType.DEBIT,  groceries.id),
        ("Woolworths Food",   21000,   TransactionType.DEBIT,  None),
        ("Rent Payment",      1200000, TransactionType.DEBIT,  rent.id),
        ("Salary Deposit",    2500000, TransactionType.CREDIT, salary.id),
        ("Pick n Pay",        12599,   TransactionType.DEBIT,  None),
    ]
    for i, (desc, amount, txn_type, cat_id) in enumerate(txns, start=1):
        db.add(Transaction(
            account_id=account.id,
            batch_id=batch.id,
            date=date(2026, 4, i),
            description=desc,
            amount_cents=amount,
            type=txn_type,
            original_description=desc,
            original_amount_cents=amount,
            dedup_hash=f"seed_tx_{i}",
            category_id=cat_id,
        ))

    db.commit()
    db.close()
    print("Successfully seeded test data for Phase 3.")


if __name__ == "__main__":
    seed()
