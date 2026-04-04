"""
ImportService — orchestrates PDF import: parse, dedup, store, snapshot, reconcile.

Deduplication strategy:
  1. File-level: SHA-256 hash of raw PDF bytes checked before processing (DuplicateFileError).
  2. Transaction-level: SHA-256 of (account_id, date, amount_cents, normalised_description)
     stored as dedup_hash. Unique DB constraint catches cross-statement duplicates.
"""

from __future__ import annotations

import hashlib
import json
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.adapters import (
    DuplicateFileError,
    ScannedPDFError,
    UnsupportedBankError,
    get_adapter,
    is_scanned_pdf,
)
from app.adapters.base import ParsedTransaction
from app.repository.account_repo import AccountRepository
from app.repository.import_batch_repo import ImportBatchRepository
from app.repository.snapshot_repo import SnapshotRepository
from app.repository.transaction_repo import TransactionRepository
from app.schemas.imports import ImportResult
from app.services.categorization_service import CategorizationService


class ImportService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self._account_repo = AccountRepository(db)
        self._transaction_repo = TransactionRepository(db)
        self._import_batch_repo = ImportBatchRepository(db)
        self._snapshot_repo = SnapshotRepository(db)
        self._categorization_service = CategorizationService(db)

    def import_pdf(
        self, account_id: UUID, filename: str, pdf_bytes: bytes
    ) -> ImportResult:
        """
        Import a PDF statement for the given account.

        Steps:
          1. Detect scanned PDF (< 100 extractable chars).
          2. Verify account exists.
          3. Resolve adapter from account.institution.
          4. Check file-level duplicate (SHA-256).
          5. Parse statement.
          6. Create ImportBatch.
          7. Insert transactions with per-row savepoint for dedup.
          8. Record closing-balance snapshot.
          9. Reconcile.
         10. Commit.
        """
        # Step 1: Scanned PDF guard
        if is_scanned_pdf(pdf_bytes):
            raise ScannedPDFError("PDF appears to be scanned/image-only")

        # Step 2: Verify account exists (raises 404 if not)
        account = self._account_repo.get_or_404(account_id)

        # Step 3: Resolve adapter (raises UnsupportedBankError if not in registry)
        adapter = get_adapter(account.institution)

        # Step 4: File-level dedup
        file_hash = hashlib.sha256(pdf_bytes).hexdigest()
        if self._import_batch_repo.exists_by_hash(file_hash):
            raise DuplicateFileError(f"File with hash {file_hash} already imported")

        # Step 5: Parse
        parsed = adapter.parse(pdf_bytes)

        # Step 6: Create import batch record
        batch = self._import_batch_repo.create(account_id, filename, file_hash)

        # Step 7: Insert transactions with savepoint dedup
        added = 0
        skipped = 0
        for txn in parsed.transactions:
            dedup_hash = self._compute_dedup_hash(account_id, txn)
            sp = self.db.begin_nested()
            try:
                transaction = self._transaction_repo.create(account_id, batch.id, txn, dedup_hash)
                self._categorization_service.apply_rules_to_transaction(transaction)
                sp.commit()
                added += 1
            except IntegrityError:
                sp.rollback()
                skipped += 1

        # Step 8: Record snapshot of closing balance at statement period end
        self._snapshot_repo.create(
            account_id, parsed.closing_balance_cents, parsed.period_end
        )

        # Step 9: Reconcile
        credits = sum(
            t.amount_cents for t in parsed.transactions if t.type == "CREDIT"
        )
        debits = sum(
            t.amount_cents for t in parsed.transactions if t.type == "DEBIT"
        )
        computed_closing = parsed.opening_balance_cents + credits - debits
        discrepancy = abs(computed_closing - parsed.closing_balance_cents)
        reconciled = discrepancy == 0

        # Step 10: Commit all at once
        self.db.commit()

        return ImportResult(
            added=added,
            skipped=skipped,
            opening_balance_cents=parsed.opening_balance_cents,
            closing_balance_cents=parsed.closing_balance_cents,
            reconciled=reconciled,
            discrepancy_cents=discrepancy,
            batch_id=batch.id,
        )

    @staticmethod
    def _compute_dedup_hash(account_id: UUID, txn: ParsedTransaction) -> str:
        """
        Compute a deterministic dedup hash for a transaction.

        Hash input: [str(account_id), date_iso, amount_cents, normalised_description]
        Normalised description: lowercased, stripped, collapse internal whitespace.
        """
        normalised = " ".join(txn.description.strip().lower().split())
        payload = json.dumps(
            [str(account_id), txn.date.isoformat(), txn.amount_cents, normalised],
            sort_keys=True,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()
