"""
AccountRepository — CRUD operations for the Account model.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.account import Account
from app.schemas.account import AccountCreate, AccountUpdate


class AccountRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: AccountCreate) -> Account:
        """Insert a new Account row and return the ORM object."""
        account = Account(
            name=data.name,
            type=data.type,
            institution=data.institution,
        )
        self.db.add(account)
        self.db.flush()
        return account

    def update(self, account: Account, data: AccountUpdate) -> Account:
        """Update existing Account record with partial data."""
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(account, field, value)
        self.db.flush()
        return account

    def get(self, account_id: UUID) -> Account | None:
        """Fetch an account by id; soft-deleted rows are filtered automatically."""
        return self.db.get(Account, account_id)

    def get_by_identifier(self, identifier: str) -> Account | None:
        """Fetch an account by its account_identifier; returns None if not found."""
        return (
            self.db.query(Account)
            .filter(Account.account_identifier == identifier)
            .first()
        )

    def get_or_404(self, account_id: UUID) -> Account:
        """Fetch account or raise HTTP 404 if not found."""
        account = self.get(account_id)
        if account is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Account {account_id} not found",
            )
        return account

    def list_all(self) -> list[Account]:
        """Return all non-deleted accounts ordered by created_at DESC."""
        return (
            self.db.query(Account)
            .order_by(Account.created_at.desc())
            .all()
        )

    def soft_delete(self, account: Account) -> None:
        """Mark the account as deleted by setting deleted_at."""
        account.deleted_at = datetime.now(timezone.utc)
        self.db.flush()
