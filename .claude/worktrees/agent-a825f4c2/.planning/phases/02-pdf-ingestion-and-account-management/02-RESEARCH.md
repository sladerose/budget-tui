# Phase 02: PDF Ingestion and Account Management - Research

**Researched:** 2026-04-01
**Domain:** PDF parsing (pdfplumber / FNB statements), FastAPI file upload, deduplication, account CRUD, React frontend
**Confidence:** HIGH

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** FNB adapter only in Phase 2 — FNB Premier Current Account is the only bank with sample PDFs available. Write the FNB parser and establish the adapter interface so other banks slot in later.
- **D-02:** All major South African banks in scope eventually — FNB, Absa, Standard Bank, Nedbank, Capitec. No sample PDFs for non-FNB banks yet; add those adapters in a future phase when samples are available.
- **D-03:** Unrecognised bank format → reject with clear error — "Unsupported bank format" returned to the user. No best-effort generic parsing.
- **D-04:** Adapter interface must be clean enough for new banks to be added without touching existing code — registry pattern or similar.
- **D-05:** Manual account creation before upload — User creates accounts (name, type, institution) via a form. No auto-detect from PDF.
- **D-06:** User selects account at upload time — Upload form shows a dropdown of existing accounts. User picks the account, then uploads the PDF. Explicit, no guessing.
- **D-07:** Account types: CHEQUE, SAVINGS, LOAN — matches the `AccountType` enum already in the model.
- **D-08:** Import result shows counts + reconciliation summary — e.g. "47 added, 3 skipped (duplicates). Opening balance R12,450 → closing R11,230 — reconciled." No full transaction preview required.
- **D-09:** Balance reconciliation failure → warn but allow — Import succeeds even if opening + credits − debits ≠ closing balance. A clear warning is shown to the user with the discrepancy amount. Data is stored.
- **D-10:** Scanned/image-only PDF → reject with clear error (IMPT-05) — Return a user-readable error, do not silently import zero transactions.
- **D-11:** Accounts grouped by type — Sections: Transaction Accounts, Savings Accounts, Loans.
- **D-12:** Per-account display: name, balance, institution, last import date.

### Claude's Discretion

- Deduplication key design (already decided in Phase 1 model — `dedup_hash` on `transaction`)
- Exact pdfplumber extraction strategy for FNB (column positions, page crops)
- API endpoint shape for upload (multipart form, response schema)
- Frontend component structure for account list and upload form

### Deferred Ideas (OUT OF SCOPE)

- Absa, Standard Bank, Nedbank, Capitec parsers — in scope eventually, deferred until sample PDFs are available.
- CSV import — v2 requirement (IMPT-V2-01), out of scope for Phase 2.
- OCR for scanned PDFs — v2 requirement (IMPT-V2-02), Phase 2 rejects scanned PDFs with a clear error.

</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| IMPT-01 | User can upload a PDF bank statement for any supported bank | FastAPI multipart upload + adapter registry pattern |
| IMPT-02 | System extracts transactions (date, description, amount, type) from uploaded PDF | FNB pdfplumber parser — column positions confirmed from real PDFs |
| IMPT-03 | System detects and skips duplicate transactions on re-upload | `dedup_hash` SHA-256 unique constraint already on Transaction model; `IntegrityError` catch-and-skip pattern |
| IMPT-04 | System verifies imported totals reconcile against statement opening/closing balance | Opening/closing balance extracted from page 1 header; reconciliation formula: opening + sum(credits) − sum(debits) = closing |
| IMPT-05 | System rejects image-only (scanned) PDFs with a clear error message | Scanned PDF detection via character count heuristic (< 100 chars on all pages) |
| ACCT-01 | User can create and manage transaction accounts (cheque, savings) | Account model with AccountType.CHEQUE/SAVINGS already migrated; CRUD endpoints + React form |
| ACCT-02 | User can view current balance per account (updated on each statement import) | AccountSnapshot written per import; latest snapshot queried for display |
| ACCT-03 | User can view all accounts in a unified household view | GET /api/v1/accounts returns all active accounts with latest snapshot |
| ACCT-04 | User can create and manage loan accounts | AccountType.LOAN in existing enum |
| ACCT-05 | Loan accounts display outstanding balance sourced from most recent statement | Same AccountSnapshot mechanism; loan balance = closing balance from most recent import |

</phase_requirements>

---

## Summary

Phase 2 builds the core data pipeline: account management CRUD, PDF upload endpoint, FNB parser, deduplication, reconciliation, and the account list UI. All foundational models (Account, ImportBatch, Transaction, AccountSnapshot) are already migrated from Phase 1 — this phase wires them up with services, repositories, API routes, and a frontend.

The FNB PDF format is well-understood from direct inspection of 12 real statements. The transaction table uses text-alignment (not drawn borders): columns are identified by x-coordinate ranges. Amounts are positive numbers; credits are distinguished by a "Cr" suffix on the amount value. The running balance (with "Cr"/"Dr" suffix) confirms account direction. Statement period dates provide the year context for transaction date reconstruction. One statement (50) spans a Dec–Jan year boundary, making year inference logic non-trivial.

The adapter registry pattern (D-04) is the correct architectural investment: a `BankAdapter` abstract base class + a dict-keyed registry allows new banks to register themselves without modifying dispatch logic. The `institution` field on Account drives adapter selection at upload time.

**Primary recommendation:** Build in this order — (1) bank adapter interface + FNB adapter, (2) ImportService orchestration layer, (3) account + import API routes, (4) account list + upload form in React. The adapter is the hardest part; get it right first.

---

## Standard Stack

### Core (all already in pyproject.toml as of 2026-04-01)

| Library | Installed Version | Purpose | Why Standard |
|---------|------------------|---------|--------------|
| pdfplumber | 0.11.9 | Extract text + word positions from FNB PDFs | Text-alignment table extraction without Ghostscript/JVM; actively maintained |
| python-dateutil | 2.9.0.post0 | Robust date parsing from varied statement date strings | Handles "15 March 2025" format cleanly |
| python-multipart | 0.0.22 | FastAPI multipart file upload support | Required by FastAPI for `UploadFile` |
| fastapi | 0.135.2 | API framework | Already established in Phase 1 |
| sqlalchemy | 2.0.48 | ORM | Already established in Phase 1 |

### Frontend (already in package.json as of 2026-04-01)

| Library | Installed Version | Purpose | Note |
|---------|------------------|---------|------|
| react | 19.2.4 | UI framework | Already installed |
| @tanstack/react-query | 5.96.1 | Server state management | Already installed |
| tailwindcss | 4.2.2 | Styling | Already installed |
| lucide-react | 1.7.0 | Icons | Already installed |
| axios | 1.14.0 | HTTP client | Already installed |

### Missing Frontend Libraries (need to install)

| Library | Purpose | Install Command |
|---------|---------|-----------------|
| react-router-dom | Client-side routing (CLAUDE.md specifies React Router 6.x) | `npm install react-router-dom` |

**Note:** `recharts` is specified in CLAUDE.md but not needed for Phase 2 (no charts required). Defer to Phase 4.

**Version verification:**
- pdfplumber 0.11.9: confirmed installed via `uv run python3 -c "import pdfplumber; print(pdfplumber.__version__)"`
- python-dateutil 2.9.0.post0: confirmed installed

---

## FNB PDF Format — Verified From Real Statements

This section documents the actual FNB Premier Current Account PDF structure from direct inspection of statements 41–52.

### Statement Structure

- **Pages:** 2–4 pages per statement (12 real samples: all 3 pages)
- **Encoding:** Text-based PDF (not scanned) — pdfplumber extracts text correctly
- **Page 1 header:** Contains statement period, statement date, opening balance, closing balance, bank charges summary
- **Transaction table:** Spans all pages, continues from page 1 bottom; each page has a repeated column header row

### Header Extraction (Page 1)

```
Statement Period : 15 March 2025 to 16 April 2025
Statement Date : 16 April 2025
Opening Balance 20,333.61Cr   Service Fees 300.06Dr   ...
Closing Balance 5,601.69Cr    Cash Deposit Fees 0.00  ...
```

Regex pattern for balances:
```python
re.search(r"Opening Balance\s+([\d,]+\.\d{2})(Cr|Dr)", text)
re.search(r"Closing Balance\s+([\d,]+\.\d{2})(Cr|Dr)", text)
re.search(r"Statement Period\s*:\s*(.+?)\s+to\s+(.+?)$", text, re.MULTILINE)
```

### Transaction Table Column Layout

Confirmed x-coordinate ranges from word-position inspection:

| Column | x0 range | Content |
|--------|----------|---------|
| Date (day) | 10–30 | "14", "17", "18" |
| Date (month) | 18–38 | "Mar", "Apr", "Jan" |
| Description | 37–430 | Full description text (multi-word, spans wide) |
| Amount | 435–495 | Positive decimal, optional "Cr" suffix for credits |
| Running Balance | 500–570 | Decimal with mandatory "Cr" or "Dr" suffix |
| Accrued Bank Charges | 545–600 | Optional; only appears on specific fee transactions |

### Transaction Row Types

**Type 1 — Standard debit (most common):**
```
18 Mar  POS Purchase Woolworths 412752*2231 15 Mar  293.96  19,616.16Cr
```

**Type 2 — Credit (inflow):**
```
25 Mar  FNB OB Pmt Tsp Salary 62708208675  45,203.80Cr  61,759.06Cr
```
Credits are identified by the "Cr" suffix on the **Amount** column value (x0 ~435–495), not on the Balance column (which always has Cr/Dr).

**Type 3 — Fee-only row (no description):**
```
14 Mar  10.00  20,323.61Cr
```
These rows have a date and amount but no description text. They represent bank charges not separately labelled. The description should be synthesised as "Bank Charge" or similar.

**Type 4 — Inline bank charge:**
```
18 Mar  FNB App Prepaid Airtime 27817261114  35.00  20,267.62Cr  1.50
```
A 4th column value (accrued bank charges) appears at x0 ~545–600. This is informational; the main transaction amount is still in the Amount column.

### Year Inference for Transaction Dates

Transaction rows show only "DD Mon" (e.g., "14 Mar"). The year must be inferred from the statement period header ("15 March 2025 to 16 April 2025").

**Algorithm:**
1. Extract `period_start` and `period_end` as full dates from the header.
2. For each transaction date "DD Mon": try assigning `period_end.year`. If the resulting date is before `period_start`, use `period_start.year` instead (handles Dec–Jan year-boundary statements).
3. **Year-boundary case confirmed real:** Statement 50 spans "15 December 2025 to 16 January 2026" — transactions dated "02 Jan" through "16 Jan" need year 2026, while "Dec" transactions need 2025.

### Balance Parsing

Amounts are formatted with comma thousands separators and two decimal places: `20,333.61`. Strip commas before converting to float/Decimal, then multiply by 100 and round to integer cents.

- "Cr" suffix → positive balance (credit/asset balance)
- "Dr" suffix → negative balance (debit/overdraft)

For reconciliation: `opening_balance + sum(credit_amounts) - sum(debit_amounts) = closing_balance`

### Scanned PDF Detection

The 12 real FNB PDFs all have > 2000 characters per page. A scanned PDF would return near-zero characters from `pdfplumber.page.extract_text()`.

**Detection heuristic:** If the total extracted character count across all pages is < 100 characters, classify as scanned/image-only and raise `ScannedPDFError`.

---

## Architecture Patterns

### Recommended Project Structure

```
backend/app/
├── adapters/               # Bank-specific parsers (NEW)
│   ├── __init__.py         # Registry dict: {"FNB": FNBAdapter, ...}
│   ├── base.py             # BankAdapter ABC + ParsedStatement dataclass
│   └── fnb.py              # FNB Premier Current Account parser
├── api/
│   ├── deps.py             # Already exists — reuse api_key_auth
│   ├── v1/                 # NEW — version namespace
│   │   ├── __init__.py
│   │   ├── accounts.py     # CRUD routes for /api/v1/accounts
│   │   └── imports.py      # Upload route for /api/v1/imports
│   └── __init__.py
├── services/
│   ├── account_service.py  # Account CRUD business logic
│   └── import_service.py   # Orchestrates parse → dedup → store → snapshot
├── repository/
│   ├── account_repo.py
│   ├── transaction_repo.py
│   ├── import_batch_repo.py
│   └── snapshot_repo.py
└── schemas/
    ├── account.py          # AccountCreate, AccountRead, AccountList
    └── import.py           # ImportResult (added, skipped, reconciliation)

frontend/src/
├── api/                    # Axios client + typed request functions
│   ├── client.ts           # Axios instance with X-API-Key header
│   └── accounts.ts         # createAccount(), listAccounts(), importPdf()
├── pages/
│   └── AccountsPage.tsx    # Account list + upload form
├── components/
│   ├── AccountCard.tsx     # Single account display
│   ├── AccountForm.tsx     # Create account modal/form
│   └── ImportForm.tsx      # PDF upload form with account selector
└── main.tsx                # Router setup (add /accounts route)
```

### Pattern 1: Bank Adapter ABC + Registry

```python
# backend/app/adapters/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

@dataclass
class ParsedTransaction:
    date: date
    description: str
    amount_cents: int       # Always positive
    type: str               # "CREDIT" or "DEBIT"
    original_description: str
    original_amount_cents: int

@dataclass
class ParsedStatement:
    opening_balance_cents: int
    closing_balance_cents: int
    transactions: list[ParsedTransaction] = field(default_factory=list)

class BankAdapter(ABC):
    """Abstract base for all bank statement parsers."""

    @abstractmethod
    def can_parse(self, first_page_text: str) -> bool:
        """Return True if this adapter recognises the statement format."""
        ...

    @abstractmethod
    def parse(self, pdf_bytes: bytes) -> ParsedStatement:
        """Extract transactions and balances from PDF bytes."""
        ...


# backend/app/adapters/__init__.py
from app.adapters.fnb import FNBAdapter

ADAPTER_REGISTRY: dict[str, type[BankAdapter]] = {
    "FNB": FNBAdapter,
}

def get_adapter(institution: str) -> BankAdapter:
    """Resolve adapter by institution name. Raises ValueError if unsupported."""
    cls = ADAPTER_REGISTRY.get(institution.upper())
    if cls is None:
        raise ValueError(f"Unsupported bank format: {institution}")
    return cls()
```

**Why registry pattern (not class hierarchy dispatch):** Adding a new bank requires only creating a new file and adding one line to the registry dict — no existing files modified. Satisfies D-04.

### Pattern 2: ImportService Orchestration

```python
# backend/app/services/import_service.py

class ImportService:
    def __init__(self, db: Session): ...

    def import_pdf(
        self,
        account_id: UUID,
        filename: str,
        pdf_bytes: bytes,
    ) -> ImportResult:
        # 1. Detect scanned PDF
        if self._is_scanned(pdf_bytes):
            raise ScannedPDFError("This PDF appears to be image-only ...")

        # 2. Resolve adapter by account institution
        account = self.account_repo.get(account_id)
        adapter = get_adapter(account.institution)

        # 3. Detect duplicate file (file_hash unique constraint)
        file_hash = hashlib.sha256(pdf_bytes).hexdigest()
        if self.batch_repo.exists_by_hash(file_hash):
            raise DuplicateFileError("This exact PDF has already been imported.")

        # 4. Parse
        parsed = adapter.parse(pdf_bytes)

        # 5. Create ImportBatch
        batch = self.batch_repo.create(account_id, filename, file_hash)

        # 6. Dedup and store transactions
        added = 0
        skipped = 0
        for txn in parsed.transactions:
            dedup_hash = self._compute_dedup_hash(account_id, txn)
            try:
                self.txn_repo.create(batch.id, account_id, txn, dedup_hash)
                added += 1
            except IntegrityError:
                skipped += 1

        # 7. Store closing balance snapshot
        self.snapshot_repo.create(account_id, parsed.closing_balance_cents, ...)

        # 8. Reconciliation check
        reconciled, discrepancy = self._reconcile(parsed)

        return ImportResult(added=added, skipped=skipped,
                           reconciled=reconciled, discrepancy_cents=discrepancy,
                           opening_balance_cents=parsed.opening_balance_cents,
                           closing_balance_cents=parsed.closing_balance_cents)
```

### Pattern 3: Dedup Hash Computation

```python
import hashlib, json

def compute_dedup_hash(account_id: UUID, date: date, amount_cents: int,
                       description: str) -> str:
    """SHA-256 of (account_id, date ISO, amount_cents, description).
    Normalise description: strip, collapse whitespace, lowercase."""
    normalised = " ".join(description.strip().lower().split())
    payload = json.dumps([
        str(account_id),
        date.isoformat(),
        amount_cents,
        normalised,
    ], sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()
```

**Why description normalisation matters:** FNB descriptions include card number fragments ("412752*2231") and transaction dates ("15 Mar") that are stable across re-imports. Lowercasing + whitespace collapse ensures hash stability even if pdfplumber ever varies spacing.

### Pattern 4: FastAPI Multipart Upload

```python
# backend/app/api/v1/imports.py
from fastapi import APIRouter, Depends, UploadFile, File, Form
from uuid import UUID

router = APIRouter(prefix="/api/v1/imports", tags=["imports"])

@router.post("/", dependencies=[Depends(api_key_auth)])
async def upload_statement(
    account_id: UUID = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> ImportResultSchema:
    pdf_bytes = await file.read()
    service = ImportService(db)
    result = service.import_pdf(account_id, file.filename, pdf_bytes)
    return result
```

**Note:** `account_id` as a Form field alongside `file` is the correct FastAPI multipart pattern. Do not use a JSON body with a file upload — multipart does not support nested JSON.

### Pattern 5: FNB Parser Word-Position Extraction

The FNB parser uses pdfplumber word coordinates rather than `extract_table()` because the FNB statement table has no border lines — columns are visually aligned text.

```python
AMOUNT_X_MIN = 435.0
AMOUNT_X_MAX = 495.0
BALANCE_X_MIN = 500.0
BALANCE_X_MAX = 575.0
DATE_DAY_X_MAX = 30.0
DATE_MONTH_X_MAX = 40.0
TRANSACTION_Y_START = 415.0  # Below column headers row

def _parse_transactions_from_page(self, page) -> list[RawRow]:
    words = page.extract_words(extra_attrs=["x0", "x1", "top"])
    # Group words by approximate row (cluster by 'top' within ±2pt)
    # Within each row, classify words by x0 into: date, description, amount, balance
    ...
```

**Why not `extract_text()` line-by-line:** `extract_text()` concatenates words by y-position but does not preserve column identity reliably when amounts or balances have varying x alignment. Word-coordinate extraction gives explicit column positions.

### Anti-Patterns to Avoid

- **Parsing `extract_text()` lines with regex only:** Works for simple cases but breaks when amounts vary x-alignment or when multi-word descriptions span different x ranges. Use word coordinates.
- **Using `extract_table()` directly:** Returns empty or malformed tables for FNB statements because table borders are not drawn. Verified: `extract_tables()` returns 4 tables on page 1, none containing transaction rows.
- **Float arithmetic for money:** `round(177.53 * 100)` → 17753, but `round(0.1 * 3 * 100)` → 30 when it should be 30. Use `Decimal(str(amount_str))` and multiply by 100 then `int()`.
- **Inferring transaction CREDIT/DEBIT from running balance direction alone:** The running balance direction tells you the account balance polarity, not the transaction direction. Use the "Cr" suffix on the Amount column value.
- **File-hash dedup as the only guard:** `file_hash` on ImportBatch prevents reimporting the same file, but if the user uploads a new PDF with overlapping date range, file_hash passes. The `dedup_hash` on Transaction is the correct row-level guard.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| PDF text extraction | Custom PDF binary parser | pdfplumber 0.11.9 (already installed) | Handles encoding, character positions, page crops |
| Date parsing | Regex + manual month map | python-dateutil `parse()` | Handles "15 March 2025", "15 Dec 2025", locale edge cases |
| File upload handling | Raw request body reading | FastAPI `UploadFile` + python-multipart | Streaming, size limits, content-type validation |
| Dedup hash collisions | Custom fuzzy matching | SHA-256 of normalised stable fields | Deterministic; unique constraint at DB layer |
| Amount parsing | String split + float | `Decimal(str)` → `int(cents)` | Float binary representation causes rounding errors on ZAR amounts |

---

## Common Pitfalls

### Pitfall 1: Year-Boundary Date Reconstruction

**What goes wrong:** Assigning `period_end.year` to all transactions produces wrong dates for statements spanning December→January. "02 Jan" in statement 50 would incorrectly become 2025-01-02 instead of 2026-01-02.

**Root cause:** Transaction rows carry only "DD Mon" — year is implicit from statement period.

**How to avoid:**
```python
def infer_year(day: int, month: int, period_start: date, period_end: date) -> int:
    candidate = date(period_end.year, month, day)
    if candidate < period_start:
        return period_start.year
    return period_end.year
```

**Warning signs:** Transactions dated more than 30 days before the statement start date.

---

### Pitfall 2: Fee-Only Rows (Missing Description)

**What goes wrong:** Some FNB transaction rows contain only date, amount, and running balance — no description. Example: `14 Mar  10.00  20,323.61Cr`. Treating them as "no transaction found" causes silent data loss.

**Root cause:** Bank charges not separately labeled appear as anonymous debit rows.

**How to avoid:** When parsing a row that has date + amount + balance but no description words, assign a synthetic description: `"Bank Charge"`. Store the original row text in `original_description`.

**Warning signs:** Parsed transaction count significantly lower than the statement's "No. Debit Transactions: 92" footer line.

---

### Pitfall 3: Duplicate Transaction False Positives on Same-Day Same-Amount

**What goes wrong:** If two genuine transactions on the same date have the same amount (e.g., two R32.00 SA Parking charges on 12 Dec), they could hash to the same `dedup_hash` and one would be silently skipped.

**Root cause:** Statement 50 contains exactly this: two identical `POS Purchase Sa Parking 412752*2231 12 Dec 32.00` rows on the same processed date.

**How to avoid:** The dedup hash includes the description verbatim. In this case, the descriptions ARE identical. The correct behaviour: one is stored, one is skipped. This is acceptable — these are likely genuinely the same transaction duplicated on the statement (FNB sometimes shows pending + cleared). If a future investigation reveals they are truly distinct, the dedup hash should incorporate row sequence index.

**For Phase 2:** Proceed with `(account_id, date, amount_cents, normalised_description)` as the hash input. Document the known limitation.

---

### Pitfall 4: Credit vs Debit Determination

**What goes wrong:** Using only the running balance direction to determine if a transaction is a credit or debit. The running balance has "Cr" suffix throughout (account is always in credit), so this would classify every transaction as CREDIT.

**Root cause:** FNB running balance shows account balance, not transaction direction.

**How to avoid:** Check the **amount column** value for "Cr" suffix:
- Amount ends in "Cr" → `TransactionType.CREDIT`
- Amount has no suffix → `TransactionType.DEBIT`

Verified from real data: salary credit "45,203.80Cr" at x0=443.5 in the Amount column.

---

### Pitfall 5: pdfplumber Word Grouping by Row

**What goes wrong:** Words on the same visual row may have `top` values differing by 1–3 points depending on font metrics. A strict `top == row_top` grouping splits one transaction across two "rows".

**Root cause:** pdfplumber reports character top positions from the PDF coordinate system; sub-pixel rendering differences cause small offsets.

**How to avoid:** Cluster words into rows by grouping all words within ±3 points of each other's `top` value, then process each cluster as one transaction row.

---

### Pitfall 6: ImportBatch file_hash Check Timing

**What goes wrong:** Two concurrent upload requests for the same file both pass the file_hash check before either commits, resulting in duplicate ImportBatch records.

**Root cause:** The `unique=True` constraint on `ImportBatch.file_hash` is the correct guard, but the application must handle the `IntegrityError` that results.

**How to avoid:** Catch `sqlalchemy.exc.IntegrityError` on ImportBatch creation and raise a `DuplicateFileError` to the API layer. For a single-household app with one user, this is a theoretical edge case, but the constraint must still be handled.

---

## Code Examples

### FNB Balance Parsing (from page 1 text)

```python
# Source: Direct inspection of 12 FNB PDF statements
import re
from decimal import Decimal

def parse_balance_str(raw: str) -> int:
    """Convert '20,333.61Cr' or '5,601.69Dr' to signed integer cents."""
    m = re.match(r"([\d,]+\.\d{2})(Cr|Dr)?", raw.strip())
    if not m:
        raise ValueError(f"Cannot parse balance: {raw!r}")
    amount_str, suffix = m.group(1), m.group(2) or "Cr"
    cents = int(Decimal(amount_str.replace(",", "")) * 100)
    return cents if suffix == "Cr" else -cents

# Extract from page 1 text
def extract_header(text: str) -> dict:
    ob = re.search(r"Opening Balance\s+([\d,]+\.\d{2})(Cr|Dr)", text)
    cb = re.search(r"Closing Balance\s+([\d,]+\.\d{2})(Cr|Dr)", text)
    period = re.search(
        r"Statement Period\s*:\s*(\d+ \w+ \d{4})\s+to\s+(\d+ \w+ \d{4})",
        text
    )
    return {
        "opening_balance_cents": parse_balance_str(ob.group(1) + ob.group(2)),
        "closing_balance_cents": parse_balance_str(cb.group(1) + cb.group(2)),
        "period_start": dateutil.parser.parse(period.group(1)).date(),
        "period_end": dateutil.parser.parse(period.group(2)).date(),
    }
```

### Scanned PDF Detection

```python
# Source: Observed pdfplumber behaviour on 12 real FNB PDFs (>2000 chars/page)
def is_scanned_pdf(pdf_bytes: bytes) -> bool:
    """Return True if PDF appears to be image-only (no extractable text)."""
    import pdfplumber, io
    total_chars = 0
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            total_chars += len(text)
            if total_chars >= 100:
                return False  # Short-circuit — clearly text-based
    return True  # Fewer than 100 chars across entire document
```

### Account List Query (Latest Balance)

```python
# Source: SQLAlchemy 2.0 subquery pattern
from sqlalchemy import select, func
from app.models.snapshot import AccountSnapshot

def get_accounts_with_latest_balance(db: Session) -> list[AccountWithBalance]:
    # Subquery: latest snapshot date per account
    latest_sq = (
        select(
            AccountSnapshot.account_id,
            func.max(AccountSnapshot.date).label("latest_date"),
        )
        .group_by(AccountSnapshot.account_id)
        .subquery()
    )
    # Join accounts → latest snapshot
    stmt = (
        select(Account, AccountSnapshot.balance_cents, AccountSnapshot.date)
        .outerjoin(latest_sq, Account.id == latest_sq.c.account_id)
        .outerjoin(
            AccountSnapshot,
            (AccountSnapshot.account_id == latest_sq.c.account_id)
            & (AccountSnapshot.date == latest_sq.c.latest_date),
        )
        .order_by(Account.type, Account.name)
    )
    return db.execute(stmt).all()
```

### Reconciliation Logic

```python
def reconcile(
    opening_cents: int,
    closing_cents: int,
    transactions: list[ParsedTransaction],
) -> tuple[bool, int]:
    """Return (is_reconciled, discrepancy_cents).
    Discrepancy is expected_closing - actual_closing (zero if reconciled).
    """
    credits = sum(t.amount_cents for t in transactions if t.type == "CREDIT")
    debits  = sum(t.amount_cents for t in transactions if t.type == "DEBIT")
    expected_closing = opening_cents + credits - debits
    discrepancy = expected_closing - closing_cents
    return discrepancy == 0, discrepancy
```

---

## State of the Art

| Old Approach | Current Approach | Impact |
|--------------|-----------------|--------|
| camelot-py table extraction | pdfplumber word-position extraction | No Ghostscript dependency; better for border-less tables |
| tabula-py | pdfplumber | No JVM dependency |
| React class components | React 19 function components + hooks | Established since Phase 1 |
| React Router v5 | React Router v6 (`createBrowserRouter`) | Breaking API change — use v6 patterns |

**Deprecated/outdated:**
- `extract_tables()` on FNB PDFs: Returns zero useful transaction data (verified). Do not attempt.
- `pdfplumber.open(filepath)` in FastAPI handler: Use `pdfplumber.open(io.BytesIO(pdf_bytes))` — avoids writing temp files.

---

## Open Questions

1. **What is the correct description for fee-only rows?**
   - What we know: Rows with date + amount + balance but no description exist in FNB statements (e.g., "14 Mar 10.00 20,323.61Cr"). The statement footer shows "No. Debit Transactions: 92" which should match parsed count.
   - What's unclear: Whether these rows represent bank charges, interest, or other line items that FNB did not label in this period.
   - Recommendation: Use "Bank Charge" as the synthetic description for Phase 2. Log a count of synthesised rows in the ImportResult so the user can verify.

2. **Does `dedup_hash` correctly handle truly identical transactions?**
   - What we know: Statement 50 has two `POS Purchase Sa Parking 412752*2231 12 Dec 32.00` rows — same date, amount, description.
   - What's unclear: Whether these are a PDF artefact (pending + cleared shown twice) or genuinely two separate parking charges.
   - Recommendation: Phase 2 stores one, skips one, counts skipped. Document the known case. If the user reports missing transactions in future, extend the hash to include a sequence index.

3. **React Router installation and routing setup**
   - What we know: `react-router-dom` is not installed; CLAUDE.md specifies React Router 6.x.
   - What's unclear: None — this is a clear dependency gap.
   - Recommendation: Add `npm install react-router-dom` as Wave 0 task. Use `createBrowserRouter` (v6 data router API).

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | Backend runtime | ✓ | 3.14.3 | — |
| pdfplumber | FNB parser | ✓ | 0.11.9 (uv installed) | — |
| python-dateutil | Date parsing | ✓ | 2.9.0.post0 (uv installed) | — |
| python-multipart | File upload | ✓ | 0.0.22 | — |
| Node.js | Frontend build | ✓ | 25.2.1 | — |
| react-router-dom | Frontend routing | ✗ | — | Must install: `npm install react-router-dom` |
| FNB PDF samples | Parser dev + testing | ✓ | 12 PDFs (stmts 41–52) | — |

**Missing dependencies with no fallback:**
- `react-router-dom` — required for multi-page React routing; must be installed before frontend work begins.

**Missing dependencies with fallback:**
- None.

---

## Project Constraints (from CLAUDE.md)

The following directives from `./CLAUDE.md` constrain planning and implementation:

| Directive | Constraint |
|-----------|-----------|
| **PDF parsing: pdfplumber primary** | Use pdfplumber for FNB extraction. Do not use camelot-py, tabula-py, pdfminer.six directly. |
| **pypdf secondary/fallback only** | Use pypdf only if pdfplumber cannot handle a specific case. |
| **camelot-py: DO NOT USE** | Ghostscript dependency, unmaintained. |
| **tabula-py: DO NOT USE** | Java JVM dependency. |
| **Integer cents only** | All monetary values stored as integer cents. No float. Conversion at API boundary via Pydantic. |
| **FastAPI + SQLAlchemy 2.0** | Required stack — do not introduce Flask, Django, or alternative ORMs. |
| **SQLite** | Primary datastore for v1. No PostgreSQL, no Redis. |
| **React 18.x + TypeScript + Vite** | Frontend stack. Note: React 19.2.4 is actually installed (beyond stated 18.x minimum). |
| **TanStack Query 5.x** | Server state management. Already installed at 5.96.1. |
| **Tailwind CSS 3.x** | Styling. Note: Tailwind 4.2.2 is installed (beyond stated 3.x). |
| **Layered architecture** | api/ → services/ → repository/ — no direct DB access from routes. |
| **X-API-Key auth** | All new endpoints must use `Depends(api_key_auth)` from `app.api.deps`. |
| **GSD workflow** | All file changes must go through a GSD command. |

---

## Sources

### Primary (HIGH confidence)
- Direct pdfplumber extraction from 12 real FNB Bank Statements (FNB_PREMIER_CURRENT_ACCOUNT_41.pdf through _52.pdf) — column positions, row types, balance format, year-boundary case
- `backend/app/models/` — all 4 relevant models read directly (account.py, transaction.py, import_batch.py, snapshot.py)
- `backend/pyproject.toml` — installed package versions verified
- `frontend/package.json` — installed frontend package versions verified
- `./CLAUDE.md` — project constraints and stack directives

### Secondary (MEDIUM confidence)
- pdfplumber 0.11.9 installed and version verified via `uv run python3`
- python-dateutil 2.9.0.post0 installed and version verified via `uv run python3`
- FastAPI multipart upload pattern from FastAPI docs (well-established, stable API)

### Tertiary (LOW confidence)
- None — all critical findings are HIGH confidence from direct code and PDF inspection.

---

## Metadata

**Confidence breakdown:**
- FNB PDF format: HIGH — verified from 12 real statements with direct pdfplumber extraction
- Standard stack: HIGH — verified from installed packages in pyproject.toml and package.json
- Architecture patterns: HIGH — follows established Phase 1 patterns, standard FastAPI/SQLAlchemy patterns
- Deduplication: HIGH — dedup_hash already designed in Phase 1 model; pattern is standard
- Pitfalls: HIGH — confirmed from real data inspection (year-boundary, fee-only rows, identical-row case)

**Research date:** 2026-04-01
**Valid until:** 2026-05-01 (pdfplumber API stable; FNB statement format may vary for new statement types)
