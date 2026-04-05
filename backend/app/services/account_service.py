"""
AccountService — orchestrates account CRUD using the repository layer.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.account import Account
from app.repository.account_repo import AccountRepository
from app.repository.import_batch_repo import ImportBatchRepository
from app.repository.snapshot_repo import SnapshotRepository
from app.schemas.account import AccountCreate, AccountUpdate


class AccountService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self._account_repo = AccountRepository(db)
        self._snapshot_repo = SnapshotRepository(db)
        self._import_batch_repo = ImportBatchRepository(db)

    def create(self, data: AccountCreate) -> Account:
        """Create a new account and commit."""
        account = self._account_repo.create(data)
        self.db.commit()
        return account

    def update(self, account_id: UUID, data: AccountUpdate) -> Account:
        """Update an existing account and commit."""
        account = self._account_repo.get_or_404(account_id)
        updated_account = self._account_repo.update(account, data)
        self.db.commit()
        return updated_account

    def list_with_balances(self) -> list[dict]:
        """Return all accounts with their latest balance and last import date."""
        accounts = self._account_repo.list_all()
        result = []
        for account in accounts:
            snapshot = self._snapshot_repo.latest_for_account(account.id)
            latest_batch = self._import_batch_repo.latest_for_account(account.id)
            result.append(
                {
                    "id": account.id,
                    "name": account.name,
                    "type": account.type,
                    "institution": account.institution,
                    "balance_cents": snapshot.balance_cents if snapshot else None,
                    "last_import_date": (
                        latest_batch.import_date.date() if latest_batch else None
                    ),
                }
            )
        return result

    def soft_delete(self, account_id: UUID) -> None:
        """Soft-delete an account by id (raises 404 if not found)."""
        account = self._account_repo.get_or_404(account_id)
        self._account_repo.soft_delete(account)
        self.db.commit()
