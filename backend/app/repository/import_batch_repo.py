"""
ImportBatchRepository — operations for the ImportBatch model.
"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.import_batch import ImportBatch


class ImportBatchRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def exists_by_hash(self, file_hash: str) -> bool:
        """Return True if any ImportBatch row has this file_hash."""
        return (
            self.db.query(ImportBatch)
            .filter(ImportBatch.file_hash == file_hash)
            .first()
            is not None
        )

    def create(
        self,
        account_id: UUID,
        file_name: str,
        file_hash: str,
        period_start: date,
        period_end: date,
    ) -> ImportBatch:
        """Insert a new ImportBatch row."""
        batch = ImportBatch(
            account_id=account_id,
            file_name=file_name,
            file_hash=file_hash,
            period_start=period_start,
            period_end=period_end,
        )
        self.db.add(batch)
        self.db.flush()
        return batch

    def latest_for_account(self, account_id: UUID) -> ImportBatch | None:
        """Return the most recent ImportBatch for this account, or None."""
        return (
            self.db.query(ImportBatch)
            .filter(ImportBatch.account_id == account_id)
            .order_by(ImportBatch.import_date.desc())
            .first()
        )
