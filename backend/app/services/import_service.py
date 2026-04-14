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
from app.schemas.imports import DiscoveryResult, ImportResult
from app.services.categorization_service import CategorizationService


class ImportService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self._account_repo = AccountRepository(db)
        self._transaction_repo = TransactionRepository(db)
        self._import_batch_repo = ImportBatchRepository(db)
        self._snapshot_repo = SnapshotRepository(db)
        self._categorization_service = CategorizationService(db)

    def discover_pdf(self, pdf_bytes: bytes) -> DiscoveryResult:
        """
        Extract metadata from a PDF without importing transactions.
        Used for the bulk-upload preview/routing.
        """
        import io

        import pdfplumber
        from pdfminer.pdfdocument import PDFPasswordIncorrect

        from app.adapters import auto_detect_adapter
        from app.adapters.fnb import FNBAdapter

        is_encrypted = False
        first_page_text = ""

        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                if pdf.pages:
                    first_page_text = pdf.pages[0].extract_text() or ""
        except PDFPasswordIncorrect:
            is_encrypted = True
        except Exception:
            # Other errors (corrupt PDF, etc.)
            raise UnsupportedBankError("Could not open PDF file")

        if is_encrypted:
            return DiscoveryResult(
                institution="UNKNOWN",
                account_identifier=None,
                period_start=None,
                period_end=None,
                is_encrypted=True,
            )

        # Detect adapter
        try:
            adapter = auto_detect_adapter(first_page_text)
        except UnsupportedBankError:
            return DiscoveryResult(
                institution="UNKNOWN",
                account_identifier=None,
                period_start=None,
                period_end=None,
                is_encrypted=False,
            )

        account_identifier = adapter.get_account_identifier(first_page_text)

        period_start = None
        period_end = None

        if isinstance(adapter, FNBAdapter):
            try:
                # Re-use the existing header parsing logic
                _, _, period_start, period_end = adapter._parse_header(first_page_text)
            except Exception:
                pass

        # Find institution name from registry if possible
        from app.adapters import ADAPTER_REGISTRY

        institution = "UNKNOWN"
        for name, cls in ADAPTER_REGISTRY.items():
            if isinstance(adapter, cls):
                institution = name
                break

        return DiscoveryResult(
            institution=institution,
            account_identifier=account_identifier,
            period_start=period_start,
            period_end=period_end,
            is_encrypted=False,
        )

    def import_pdf(
        self, account_id: UUID | None, filename: str, pdf_bytes: bytes
    ) -> ImportResult:
        """
        Import a PDF statement.

        If account_id is None, attempts to auto-detect the account using
        the account_identifier extracted from the PDF.

        Steps:
          1. Detect scanned PDF (< 100 extractable chars).
          2. Resolve account_id if not provided.
          3. Verify account exists.
          4. Resolve adapter from account.institution.
          5. Check file-level duplicate (SHA-256).
          6. Parse statement.
          7. Create ImportBatch.
          8. Insert transactions with per-row savepoint for dedup.
          9. Record closing-balance snapshot.
          10. Reconcile.
         11. Commit.
        """
        # Step 1: Scanned PDF guard
        if is_scanned_pdf(pdf_bytes):
            raise ScannedPDFError("PDF appears to be scanned/image-only")

        # Step 2: Resolve account_id if needed
        if account_id is None:
            discovery = self.discover_pdf(pdf_bytes)
            if not discovery.account_identifier:
                raise UnsupportedBankError(
                    "Could not auto-detect account identifier from PDF. Please select account manually."
                )

            account = self._account_repo.get_by_identifier(discovery.account_identifier)
            if not account:
                raise UnsupportedBankError(
                    f"No account found matching identifier '{discovery.account_identifier}'. "
                    "Please link the account identifier manually first."
                )
            account_id = account.id
        else:
            # Verify account exists (raises 404 if not)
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
        batch = self._import_batch_repo.create(
            account_id,
            filename,
            file_hash,
            parsed.period_start,
            parsed.period_end,
        )

        # Step 7: Insert transactions with savepoint dedup
        added = 0
        skipped = 0
        for txn in parsed.transactions:
            dedup_hash = self._compute_dedup_hash(account_id, txn)
            sp = self.db.begin_nested()
            try:
                transaction = self._transaction_repo.create(
                    account_id, batch.id, txn, dedup_hash
                )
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
        credits = sum(t.amount_cents for t in parsed.transactions if t.type == "CREDIT")
        debits = sum(t.amount_cents for t in parsed.transactions if t.type == "DEBIT")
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
