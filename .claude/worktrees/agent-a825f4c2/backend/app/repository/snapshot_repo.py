"""
SnapshotRepository — operations for the AccountSnapshot model.
"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.snapshot import AccountSnapshot


class SnapshotRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self, account_id: UUID, balance_cents: int, snapshot_date: date
    ) -> AccountSnapshot:
        """Insert a new AccountSnapshot row."""
        snapshot = AccountSnapshot(
            account_id=account_id,
            balance_cents=balance_cents,
            date=snapshot_date,
        )
        self.db.add(snapshot)
        self.db.flush()
        return snapshot

    def latest_for_account(self, account_id: UUID) -> AccountSnapshot | None:
        """Return the AccountSnapshot with the most recent date for this account."""
        return (
            self.db.query(AccountSnapshot)
            .filter(AccountSnapshot.account_id == account_id)
            .order_by(AccountSnapshot.date.desc())
            .first()
        )
