"""
FNB Premier Current Account PDF adapter.

Parses FNB bank statement PDFs using word-coordinate-based extraction via pdfplumber.
Column boundaries confirmed from direct inspection of real FNB statements 41-52.

Column layout (x-coordinate ranges):
  DATE_DAY     x0  < 25     "14", "17", "18"
  DATE_MONTH   x0  < 35     "Mar", "Apr", "Jan"
  DESCRIPTION  37 <= x0 < 430
  AMOUNT       430 <= x0 < 500
  BALANCE      500 <= x0 < 580
  BANK_CHARGE  580 <= x0        (optional; informational only)
"""

from __future__ import annotations

import io
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal

import pdfplumber
from dateutil import parser as dateutil_parser

from app.adapters.base import BankAdapter, ParsedStatement, ParsedTransaction, ScannedPDFError

# ---------------------------------------------------------------------------
# Column x-coordinate boundaries
# ---------------------------------------------------------------------------

DATE_DAY_X_MAX = 25      # "14", "17", etc.
DATE_MONTH_X_MAX = 36    # "Mar", "Apr", etc. — month abbreviation or full month name
DESCRIPTION_X_MIN = 37   # Description text starts here
AMOUNT_X_MIN = 430       # Amount column (positive decimal, optional "Cr" suffix)
AMOUNT_X_MAX = 500
BALANCE_X_MIN = 500      # Running balance (always has Cr/Dr suffix)
BALANCE_X_MAX = 580

# Row clustering tolerance: words within this many points of vertical position
# are treated as belonging to the same row
ROW_CLUSTER_TOLERANCE = 3


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------


def _amount_to_cents(raw: str) -> tuple[int, str]:
    """
    Parse an amount string from the Amount column.

    Returns (amount_cents: int, transaction_type: str).
    amount_cents is always positive.
    transaction_type is "CREDIT" if raw ends with "Cr", else "DEBIT".
    """
    raw = raw.strip()
    if raw.endswith("Cr"):
        tx_type = "CREDIT"
        numeric = raw[:-2]
    elif raw.endswith("Dr"):
        # Debit explicitly marked (unusual, but handle it)
        tx_type = "DEBIT"
        numeric = raw[:-2]
    else:
        tx_type = "DEBIT"
        numeric = raw

    numeric = numeric.replace(",", "")
    cents = int(Decimal(numeric) * 100)
    return cents, tx_type


def _infer_year(day: int, month: int, period_start: date, period_end: date) -> date:
    """
    Infer the full year for a "DD Mon" transaction date.

    Algorithm:
      1. Try period_end.year first.
      2. If the candidate date is before period_start, use period_start.year instead.
      3. If the candidate date is after period_end, try period_start.year — use it
         only if it falls within [period_start, period_end].

    This correctly handles:
    - Same-year statements (e.g., Mar 2025 to Apr 2025): straightforward.
    - Year-boundary statements (e.g., Dec 2025 to Jan 2026):
        "02 Jan" → try 2026-01-02: not < 2025-12-15, and not > 2026-01-16 → 2026-01-02 ✓
        "30 Dec" → try 2026-12-30: not < 2025-12-15, but > 2026-01-16, so try 2025-12-30:
                   is 2025-12-30 in [2025-12-15, 2026-01-16]? Yes → 2025-12-30 ✓
    """
    try:
        candidate = date(period_end.year, month, day)
    except ValueError:
        candidate = date(period_start.year, month, day)

    # If candidate is before period_start, shift forward to period_start.year
    if candidate < period_start:
        try:
            return date(period_start.year, month, day)
        except ValueError:
            pass

    # If candidate is after period_end, try period_start.year and use it if in range
    if candidate > period_end:
        try:
            alt = date(period_start.year, month, day)
            if period_start <= alt <= period_end:
                return alt
        except ValueError:
            pass

    return candidate


def _cluster_words_into_rows(words: list[dict]) -> dict[float, list[dict]]:
    """
    Group words by their vertical position (top) into rows.

    Words within ROW_CLUSTER_TOLERANCE points of each other are in the same row.
    Returns {representative_top: [word, ...]}.
    """
    if not words:
        return {}

    # Sort by top position
    sorted_words = sorted(words, key=lambda w: w["top"])

    rows: dict[float, list[dict]] = {}
    current_top = None

    for word in sorted_words:
        t = word["top"]
        if current_top is None or abs(t - current_top) > ROW_CLUSTER_TOLERANCE:
            current_top = t
        rows.setdefault(current_top, []).append(word)

    return rows


def _find_table_start_top(words: list[dict]) -> float | None:
    """
    Locate the column header row ("Date Description Amount Balance") and return
    the top-coordinate of the first transaction row below it.

    Returns None if the header cannot be found.
    """
    rows = _cluster_words_into_rows(words)
    sorted_tops = sorted(rows.keys())

    for top in sorted_tops:
        texts = {w["text"] for w in rows[top]}
        # The column header row contains "Date" and "Amount" (and typically "Description" and "Balance")
        if "Date" in texts and "Amount" in texts:
            return top  # We return the header row top; caller skips rows <= this

    return None


# ---------------------------------------------------------------------------
# Adapter
# ---------------------------------------------------------------------------


class FNBAdapter(BankAdapter):
    """Parser for FNB Premier Current Account PDF statements."""

    # ------------------------------------------------------------------
    # can_parse
    # ------------------------------------------------------------------

    def can_parse(self, first_page_text: str) -> bool:
        """Return True if the page text looks like an FNB statement."""
        return "FNB" in first_page_text and "Statement Period" in first_page_text

    def get_account_identifier(self, first_page_text: str) -> str | None:
        """Extract the FNB account number from the statement header."""
        m = re.search(r"(?:Account|Account Number)\s*:\s*(\d+)", first_page_text)
        if m:
            return m.group(1)
        return None

    # ------------------------------------------------------------------
    # parse
    # ------------------------------------------------------------------

    def parse(self, pdf_bytes: bytes) -> ParsedStatement:
        """
        Parse an FNB Premier Current Account PDF.

        Raises ScannedPDFError if the PDF has no extractable text.
        """
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            # --- Scanned PDF guard ---
            total_chars = sum(len(p.extract_text() or "") for p in pdf.pages)
            if total_chars < 100:
                raise ScannedPDFError(
                    "PDF appears to be a scanned/image-only document (< 100 extractable characters). "
                    "Please upload a text-based PDF statement."
                )

            # --- Extract header from page 1 ---
            page1_text = pdf.pages[0].extract_text() or ""
            opening_balance_cents, closing_balance_cents, period_start, period_end = (
                self._parse_header(page1_text)
            )

            # --- Extract transactions from all pages ---
            transactions: list[ParsedTransaction] = []
            for page in pdf.pages:
                page_words = page.extract_words()
                page_txns = self._extract_transactions_from_page(
                    page_words, period_start, period_end
                )
                transactions.extend(page_txns)

        return ParsedStatement(
            opening_balance_cents=opening_balance_cents,
            closing_balance_cents=closing_balance_cents,
            transactions=transactions,
            period_start=period_start,
            period_end=period_end,
        )

    # ------------------------------------------------------------------
    # Header parsing
    # ------------------------------------------------------------------

    def _parse_header(
        self, text: str
    ) -> tuple[int, int, date, date]:
        """
        Extract opening/closing balances and statement period from page 1 text.

        Returns (opening_balance_cents, closing_balance_cents, period_start, period_end).
        """
        # Opening balance
        m = re.search(r"Opening Balance\s+([\d,]+\.\d{2})(Cr|Dr)", text)
        if not m:
            raise ValueError("Could not find Opening Balance in statement header")
        opening_raw = m.group(1) + m.group(2)
        opening_balance_cents = self._parse_balance(opening_raw)

        # Closing balance
        m = re.search(r"Closing Balance\s+([\d,]+\.\d{2})(Cr|Dr)", text)
        if not m:
            raise ValueError("Could not find Closing Balance in statement header")
        closing_raw = m.group(1) + m.group(2)
        closing_balance_cents = self._parse_balance(closing_raw)

        # Statement period
        m = re.search(
            r"Statement Period\s*:\s*(\d+ \w+ \d{4})\s+to\s+(\d+ \w+ \d{4})",
            text,
        )
        if not m:
            raise ValueError("Could not find Statement Period in statement header")
        period_start = dateutil_parser.parse(m.group(1)).date()
        period_end = dateutil_parser.parse(m.group(2)).date()

        return opening_balance_cents, closing_balance_cents, period_start, period_end

    @staticmethod
    def _parse_balance(raw: str) -> int:
        """Parse "20,333.61Cr" → positive cents, "5,601.69Dr" → negative cents."""
        raw = raw.strip()
        if raw.endswith("Cr"):
            sign = 1
            numeric = raw[:-2]
        elif raw.endswith("Dr"):
            sign = -1
            numeric = raw[:-2]
        else:
            sign = 1
            numeric = raw
        numeric = numeric.replace(",", "")
        return sign * int(Decimal(numeric) * 100)

    # ------------------------------------------------------------------
    # Transaction extraction
    # ------------------------------------------------------------------

    def _extract_transactions_from_page(
        self,
        words: list[dict],
        period_start: date,
        period_end: date,
    ) -> list[ParsedTransaction]:
        """
        Extract transaction rows from a single page's word list.

        Strategy:
        1. Find the column header row (Date/Description/Amount/Balance).
        2. Discard all rows at or above that header.
        3. Classify each remaining row's words by x-coordinate into column buckets.
        4. Build ParsedTransaction from each row that has a date and amount.
        """
        header_top = _find_table_start_top(words)
        if header_top is None:
            return []

        # Only keep words below the column header row
        table_words = [w for w in words if w["top"] > header_top + ROW_CLUSTER_TOLERANCE]
        rows = _cluster_words_into_rows(table_words)

        transactions: list[ParsedTransaction] = []

        for top in sorted(rows.keys()):
            row_words = sorted(rows[top], key=lambda w: w["x0"])

            # --- Classify words by column ---
            date_words: list[str] = []
            desc_words: list[str] = []
            amount_words: list[str] = []
            balance_words: list[str] = []

            for w in row_words:
                x0 = w["x0"]
                text = w["text"]
                if x0 < DATE_MONTH_X_MAX:
                    date_words.append(text)
                elif DESCRIPTION_X_MIN <= x0 < AMOUNT_X_MIN:
                    desc_words.append(text)
                elif AMOUNT_X_MIN <= x0 < AMOUNT_X_MAX:
                    amount_words.append(text)
                elif BALANCE_X_MIN <= x0 < BALANCE_X_MAX:
                    balance_words.append(text)
                # Ignore accrued bank charges column (x0 >= BALANCE_X_MAX)

            # --- Validate: must have a date and an amount to be a transaction ---
            if len(date_words) < 1 or len(amount_words) < 1:
                continue

            # --- Parse date ---
            date_str = " ".join(date_words)  # e.g. "14 Mar" or "14 Mar" (day + month abbrev)
            tx_date = self._parse_transaction_date(date_str, period_start, period_end)
            if tx_date is None:
                continue

            # --- Parse amount ---
            amount_str = " ".join(amount_words)
            try:
                amount_cents, tx_type = _amount_to_cents(amount_str)
            except Exception:
                continue

            # Skip zero-amount rows (can appear as formatting artefacts)
            if amount_cents <= 0:
                continue

            # --- Build description ---
            if desc_words:
                description = " ".join(desc_words)
            else:
                # Fee-only row: date + amount + balance, no description text
                description = "Bank Charge"

            transactions.append(
                ParsedTransaction(
                    date=tx_date,
                    description=description,
                    amount_cents=amount_cents,
                    type=tx_type,
                    original_description=description,
                    original_amount_cents=amount_cents,
                )
            )

        return transactions

    @staticmethod
    def _parse_transaction_date(
        date_str: str, period_start: date, period_end: date
    ) -> date | None:
        """
        Parse "DD Mon" (e.g. "14 Mar") to a full date using year inference.

        Returns None if the string cannot be parsed as a day+month combination.
        """
        parts = date_str.strip().split()
        if len(parts) < 2:
            return None

        # parts[0] should be a day number, parts[1] a month abbreviation
        try:
            day = int(parts[0])
        except ValueError:
            return None

        month_str = parts[1]
        try:
            parsed = dateutil_parser.parse(f"1 {month_str} 2000")
            month = parsed.month
        except Exception:
            return None

        return _infer_year(day, month, period_start, period_end)
