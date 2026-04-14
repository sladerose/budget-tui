"""
Bank adapter base classes, data structures, and shared utilities.

All financial amounts are stored as integer cents (never float).
Decimal is used for intermediate arithmetic to avoid floating-point errors.
"""

from __future__ import annotations

import io
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class ScannedPDFError(Exception):
    """Raised when a PDF has < 100 extractable characters (likely image-only/scanned)."""


class UnsupportedBankError(Exception):
    """Raised when no registered adapter recognises the PDF."""


class DuplicateFileError(Exception):
    """Raised when the file hash already exists in the database."""


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class ParsedTransaction:
    """A single financial transaction extracted from a bank statement."""

    date: date
    description: str
    amount_cents: int          # Always positive
    type: str                  # "CREDIT" or "DEBIT"
    original_description: str
    original_amount_cents: int


@dataclass
class ParsedStatement:
    """The full result of parsing a bank statement PDF."""

    opening_balance_cents: int
    closing_balance_cents: int
    transactions: list[ParsedTransaction] = field(default_factory=list)
    period_start: date = None
    period_end: date = None


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------


class BankAdapter(ABC):
    """Abstract base class for bank-specific PDF parsers."""

    @abstractmethod
    def can_parse(self, first_page_text: str) -> bool:
        """Return True if this adapter recognises the PDF format."""

    @abstractmethod
    def parse(self, pdf_bytes: bytes) -> ParsedStatement:
        """Parse the PDF bytes and return a ParsedStatement."""

    @abstractmethod
    def get_account_identifier(self, first_page_text: str) -> str | None:
        """Extract the account number or other unique identifier from the PDF header."""


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def is_scanned_pdf(pdf_bytes: bytes) -> bool:
    """
    Return True if the PDF appears to be a scanned/image-only document.

    Detection heuristic: total extractable character count across all pages
    is less than 100 characters.  Short-circuits as soon as 100 chars are found.

    Also returns True if the bytes are not a valid PDF at all (e.g. corrupt
    or non-PDF content), since such files cannot be text-extracted.
    """
    import pdfplumber  # local import to keep dependency optional at module level

    total_chars = 0
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                total_chars += len(text)
                if total_chars >= 100:
                    return False
    except Exception:
        # Non-PDF bytes or corrupt PDF — treat as unreadable/scanned
        return True
    return True


def parse_balance_str(raw: str) -> int:
    """
    Convert a balance string like "20,333.61Cr" or "5,601.69Dr" to signed integer cents.

    "Cr" suffix  →  positive (credit/asset balance)
    "Dr" suffix  →  negative (debit/overdraft balance)

    Uses Decimal for precision — never float.
    Raises ValueError if the string cannot be parsed.
    """
    raw = raw.strip()
    if raw.endswith("Cr"):
        sign = 1
        numeric_str = raw[:-2]
    elif raw.endswith("Dr"):
        sign = -1
        numeric_str = raw[:-2]
    else:
        # No suffix — treat as positive
        sign = 1
        numeric_str = raw

    # Remove thousands separators
    numeric_str = numeric_str.replace(",", "")

    try:
        amount = Decimal(numeric_str)
    except InvalidOperation as exc:
        raise ValueError(f"Cannot parse balance string: {raw!r}") from exc

    cents = int(amount * 100)
    return sign * cents
