"""
Integration tests for the FNB adapter using real PDF bank statements.

These tests require the PDF files in "FNB Bank Statements/" at the project root.
They verify correct extraction of transactions, balances, year-boundary handling,
credit/debit classification, and scanned PDF detection.
"""

from __future__ import annotations

import pathlib

import pdfplumber
import pytest

from app.adapters import (
    ADAPTER_REGISTRY,
    FNBAdapter,
    UnsupportedBankError,
    get_adapter,
    is_scanned_pdf,
)
from app.adapters.base import ParsedStatement

# ---------------------------------------------------------------------------
# Fixture paths
# ---------------------------------------------------------------------------

def _find_project_root() -> pathlib.Path:
    """
    Find the project root by locating the git common directory.

    Works correctly in git worktrees, where __file__ resolves to a worktree
    path that may be nested several levels inside the real project root.
    """
    import subprocess

    try:
        tests_dir = pathlib.Path(__file__).parent
        common_dir = subprocess.check_output(
            ["git", "rev-parse", "--git-common-dir"],
            cwd=tests_dir,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        # common_dir may be relative to tests_dir — resolve from there
        return (tests_dir / common_dir).resolve().parent
    except Exception:
        # Fallback: 3 levels up from tests/ (only works in non-worktree layout)
        return pathlib.Path(__file__).resolve().parent.parent.parent


PDF_DIR = _find_project_root() / "FNB Bank Statements"
STMT_41 = PDF_DIR / "FNB_PREMIER_CURRENT_ACCOUNT_41.pdf"
STMT_50 = PDF_DIR / "FNB_PREMIER_CURRENT_ACCOUNT_50.pdf"


@pytest.fixture(scope="module")
def stmt_41_bytes() -> bytes:
    """Raw bytes for statement 41 (Mar-Apr 2025, same year)."""
    return STMT_41.read_bytes()


@pytest.fixture(scope="module")
def stmt_50_bytes() -> bytes:
    """Raw bytes for statement 50 (Dec 2025 – Jan 2026, year-boundary)."""
    return STMT_50.read_bytes()


@pytest.fixture(scope="module")
def stmt_41_parsed(stmt_41_bytes) -> ParsedStatement:
    """Parsed result for statement 41."""
    adapter = FNBAdapter()
    return adapter.parse(stmt_41_bytes)


@pytest.fixture(scope="module")
def stmt_50_parsed(stmt_50_bytes) -> ParsedStatement:
    """Parsed result for statement 50."""
    adapter = FNBAdapter()
    return adapter.parse(stmt_50_bytes)


# ---------------------------------------------------------------------------
# Test class
# ---------------------------------------------------------------------------


class TestFNBAdapter:

    # ------------------------------------------------------------------
    # Test 1: balances are non-zero integers
    # ------------------------------------------------------------------

    def test_parse_statement_41_returns_balances(self, stmt_41_parsed):
        """Statement 41 must have non-zero opening and closing balances."""
        result = stmt_41_parsed
        assert isinstance(result.opening_balance_cents, int), (
            "opening_balance_cents must be an int"
        )
        assert isinstance(result.closing_balance_cents, int), (
            "closing_balance_cents must be an int"
        )
        assert result.opening_balance_cents != 0, "opening_balance_cents must be non-zero"
        assert result.closing_balance_cents != 0, "closing_balance_cents must be non-zero"

    # ------------------------------------------------------------------
    # Test 2: transaction list is non-empty
    # ------------------------------------------------------------------

    def test_parse_statement_41_has_transactions(self, stmt_41_parsed):
        """Statement 41 must contain at least one transaction."""
        assert len(stmt_41_parsed.transactions) > 0, "Expected transactions, got empty list"

    # ------------------------------------------------------------------
    # Test 3: all transactions have required fields
    # ------------------------------------------------------------------

    def test_transactions_have_required_fields(self, stmt_41_parsed):
        """Every transaction must have a valid date, description, amount, and type."""
        from datetime import date as date_type

        for i, txn in enumerate(stmt_41_parsed.transactions):
            assert isinstance(txn.date, date_type), (
                f"Transaction {i}: date must be a datetime.date, got {type(txn.date)}"
            )
            assert isinstance(txn.description, str) and txn.description.strip(), (
                f"Transaction {i}: description must be a non-empty string"
            )
            assert isinstance(txn.amount_cents, int) and txn.amount_cents > 0, (
                f"Transaction {i}: amount_cents must be a positive int, got {txn.amount_cents}"
            )
            assert txn.type in ("CREDIT", "DEBIT"), (
                f"Transaction {i}: type must be 'CREDIT' or 'DEBIT', got {txn.type!r}"
            )

    # ------------------------------------------------------------------
    # Test 4: reconciliation — opening + credits − debits == closing
    # ------------------------------------------------------------------

    def test_reconciliation_statement_41(self, stmt_41_parsed):
        """Statement 41 must reconcile exactly: opening + credits − debits = closing."""
        result = stmt_41_parsed
        credits = sum(t.amount_cents for t in result.transactions if t.type == "CREDIT")
        debits = sum(t.amount_cents for t in result.transactions if t.type == "DEBIT")
        reconciled = result.opening_balance_cents + credits - debits
        assert reconciled == result.closing_balance_cents, (
            f"Reconciliation failed: "
            f"{result.opening_balance_cents} + {credits} - {debits} = {reconciled}, "
            f"expected {result.closing_balance_cents} (diff {reconciled - result.closing_balance_cents})"
        )

    # ------------------------------------------------------------------
    # Test 5: year-boundary statement 50 has transactions in both 2025 and 2026
    # ------------------------------------------------------------------

    def test_year_boundary_statement_50(self, stmt_50_parsed):
        """Statement 50 (Dec 2025 – Jan 2026) must contain transactions in both years."""
        result = stmt_50_parsed
        years = {t.date.year for t in result.transactions}
        assert 2025 in years, (
            f"Expected at least one 2025 transaction in year-boundary statement, found years: {sorted(years)}"
        )
        assert 2026 in years, (
            f"Expected at least one 2026 transaction in year-boundary statement, found years: {sorted(years)}"
        )

    # ------------------------------------------------------------------
    # Test 6: real FNB PDFs are not classified as scanned
    # ------------------------------------------------------------------

    def test_is_scanned_pdf_false_for_real(self, stmt_41_bytes):
        """Real FNB PDFs must not be classified as scanned (they have extractable text)."""
        assert is_scanned_pdf(stmt_41_bytes) is False, (
            "Real FNB PDF was incorrectly classified as scanned/image-only"
        )

    # ------------------------------------------------------------------
    # Test 7: get_adapter("FNB") returns FNBAdapter instance
    # ------------------------------------------------------------------

    def test_get_adapter_fnb(self):
        """get_adapter('FNB') must return an FNBAdapter instance."""
        adapter = get_adapter("FNB")
        assert isinstance(adapter, FNBAdapter), (
            f"Expected FNBAdapter, got {type(adapter).__name__}"
        )

    # ------------------------------------------------------------------
    # Test 8: get_adapter("UNKNOWN") raises UnsupportedBankError
    # ------------------------------------------------------------------

    def test_get_adapter_unknown_raises(self):
        """get_adapter with an unknown institution must raise UnsupportedBankError."""
        with pytest.raises(UnsupportedBankError):
            get_adapter("UNKNOWN_BANK_XYZ")

    # ------------------------------------------------------------------
    # Test 9: can_parse returns True for real FNB statement text
    # ------------------------------------------------------------------

    def test_can_parse_fnb_text(self, stmt_41_bytes):
        """FNBAdapter.can_parse() must return True for real FNB statement page 1 text."""
        import io

        with pdfplumber.open(io.BytesIO(stmt_41_bytes)) as pdf:
            first_page_text = pdf.pages[0].extract_text() or ""

        adapter = FNBAdapter()
        assert adapter.can_parse(first_page_text) is True, (
            f"FNBAdapter.can_parse() returned False for real FNB statement"
        )

    # ------------------------------------------------------------------
    # Test 10: ADAPTER_REGISTRY contains "FNB" key
    # ------------------------------------------------------------------

    def test_adapter_registry_contains_fnb(self):
        """ADAPTER_REGISTRY must contain an 'FNB' entry."""
        assert "FNB" in ADAPTER_REGISTRY, (
            f"Expected 'FNB' in ADAPTER_REGISTRY, got keys: {list(ADAPTER_REGISTRY.keys())}"
        )

    # ------------------------------------------------------------------
    # Test 11: reconciliation on year-boundary statement 50
    # ------------------------------------------------------------------

    def test_reconciliation_statement_50(self, stmt_50_parsed):
        """Statement 50 (year-boundary) must also reconcile exactly."""
        result = stmt_50_parsed
        credits = sum(t.amount_cents for t in result.transactions if t.type == "CREDIT")
        debits = sum(t.amount_cents for t in result.transactions if t.type == "DEBIT")
        reconciled = result.opening_balance_cents + credits - debits
        assert reconciled == result.closing_balance_cents, (
            f"Year-boundary reconciliation failed: "
            f"{result.opening_balance_cents} + {credits} - {debits} = {reconciled}, "
            f"expected {result.closing_balance_cents}"
        )

    # ------------------------------------------------------------------
    # Test 12: get_account_identifier extracts account number
    # ------------------------------------------------------------------

    def test_get_account_identifier_fnb(self, stmt_41_bytes):
        """FNBAdapter.get_account_identifier() must extract the account number."""
        import io

        with pdfplumber.open(io.BytesIO(stmt_41_bytes)) as pdf:
            first_page_text = pdf.pages[0].extract_text() or ""

        adapter = FNBAdapter()
        identifier = adapter.get_account_identifier(first_page_text)
        assert identifier is not None, "Failed to extract account identifier"
        assert identifier.isdigit(), f"Account identifier should be digits, got {identifier!r}"
        assert len(identifier) >= 10, f"FNB account number should be at least 10 digits, got {identifier!r}"
