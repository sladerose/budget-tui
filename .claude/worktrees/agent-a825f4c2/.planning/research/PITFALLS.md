# Domain Pitfalls

**Domain:** Household budgeting platform — PDF bank statement ingestion
**Researched:** 2026-04-01
**Confidence:** HIGH (core pitfalls are well-established from the PDF parsing and personal finance engineering domain; loan math is deterministic)

---

## Critical Pitfalls

Mistakes that cause rewrites, data loss, or broken user trust.

---

### Pitfall 1: Assuming a Single PDF Structure Across Banks

**What goes wrong:**
Each bank generates PDF statements with an entirely different internal structure. One bank embeds a genuine text layer with UTF-8 characters; another renders statement text as vector paths (effectively images with no extractable text); a third uses a text layer but with columns reordered in the byte stream relative to visual position. A parser that works perfectly for Bank A silently produces garbage — or nothing — for Bank B.

**Warning signs:**
- Running balance on import does not reconcile to the statement's opening/closing balance
- Imported transaction count differs from the statement's own "transactions this period" count
- Date fields populated with values outside the statement period

**Prevention:**
- Build a bank-adapter pattern from day one: each bank has its own named parser, not a generic one
- After every import, automatically verify: `opening_balance + sum(debits) - sum(credits) == closing_balance` and surface the delta as a user-visible error, never silently accept a failed reconciliation
- Store the raw extracted text alongside parsed records so misparses can be diagnosed without re-obtaining the original PDF
- Treat "zero transactions extracted" as an error condition, not a valid empty result

**Phase mapping:** PDF ingestion phase. The bank-adapter pattern must be architectural from the first parser written — retrofitting it later means rewriting all parsers.

---

### Pitfall 2: Transaction Deduplication Failure on Overlapping Imports

**What goes wrong:**
Most bank statements overlap: monthly statements often include buffer days, and users sometimes upload both a monthly and quarterly summary. The same transaction appears twice in the database, inflating all spending totals and breaking reconciliation.

**Warning signs:**
- Running balance after import significantly exceeds what the bank shows
- Duplicate description/amount/date combinations visible in transaction list

**Prevention:**
- Assign a deterministic deduplication key per transaction: `hash(account_id + date + amount + normalised_description + sequential_position_in_statement)`. Do not rely solely on `date + amount` — the same amount can legitimately recur on the same day.
- On import, upsert by this key (insert if new, skip if exists) rather than blindly appending
- After import, show the user a diff: "X new transactions added, Y already existed and were skipped"
- Store import provenance on each transaction (which file, which import run) so duplicates can be diagnosed retroactively

**Phase mapping:** Must be in the ingestion phase, before any data is stored. Adding deduplication after data has been imported requires a full data audit and re-import.

---

### Pitfall 3: Floating-Point Arithmetic in Monetary Calculations

**What goes wrong:**
Using IEEE 754 floating-point (Python `float`) for currency arithmetic accumulates rounding errors. A month of transactions that sums to exactly $1,234.56 on paper produces $1,234.5600000000002 in code. This causes reconciliation assertions to fail spuriously and produces incorrect loan amortisation schedules.

**Warning signs:**
- Any monetary total in the UI that ends in many decimal places
- Reconciliation checks passing sometimes and failing other times on the same data
- Loan amortisation schedule that doesn't land on exactly $0.00 at final payment

**Prevention:**
- Store all monetary values as integer cents in the database. `$1,234.56` → `123456`. Convert to display format only at render time.
- Use Python's `decimal.Decimal` with a consistent scale and rounding mode (`ROUND_HALF_UP`) for all calculations
- For loan amortisation, the final payment must absorb any accumulated rounding difference — model this explicitly
- Write a unit test that sums 365 daily $0.01 transactions and asserts the result is exactly $3.65

**Phase mapping:** Foundational data model decision. Fix it before any financial calculations are written. Retrofitting requires a database migration and audit of all stored values.

---

### Pitfall 4: Loan Amortisation Model Mismatch

**What goes wrong:**
Home loans in practice do not match the textbook constant-payment amortisation formula. Banks use 30/365 vs 30/360 day-count conventions, compound interest monthly vs daily, and charge fees inside or outside the amortisation schedule. A self-built schedule will diverge — sometimes by hundreds of dollars per year on a home loan.

**Warning signs:**
- App-calculated balance diverges from statement-reported balance after 2-3 months
- Interest component per period does not match the breakdown on the bank statement

**Prevention:**
- Source of truth for current balance is always the bank statement, not a locally computed balance. Parse the balance directly from each loan statement.
- Use parsed balances as anchor points. Compute the amortisation schedule forward from each known anchor, not from loan origination.
- For "pay extra" scenarios, re-derive the schedule from the most recent known balance
- Document clearly that displayed amortisation is an approximation and users should verify against their bank's own schedule for financial decisions
- Store the day-count convention and compounding frequency as configurable properties on each loan

**Phase mapping:** Loan feature phase. The anchor-point approach must be the design from the start.

---

### Pitfall 5: Category Drift — Merchant Names That Change Over Time

**What goes wrong:**
A merchant that appears as `WOOLWORTHS 1234 SYDNEY` in January may appear as `WOOLWORTHS SUPERMARKETS AU` in March after a bank system upgrade. Exact-string match rules silently fail to categorise the "new" version, creating an uncategorised pile that grows over time.

**Warning signs:**
- Uncategorised transaction count rises each month without an increase in genuinely new merchants
- A merchant that was previously auto-categorised suddenly appears uncategorised

**Prevention:**
- Use substring/fuzzy matching rules, not exact match. A rule for `WOOLWORTHS` should match any description containing that token, case-insensitively.
- Store rules as patterns (regex or normalised keywords), not as literal strings
- Implement a merchant normalisation layer that strips noise tokens (store numbers, location codes) before pattern matching
- When a user manually recategorises a transaction, offer to create or update a rule for that pattern

**Phase mapping:** Categorisation phase. The pattern-based approach must be the initial design.

---

## Moderate Pitfalls

---

### Pitfall 6: Timezone and Date Boundary Errors in Monthly Summaries

**What goes wrong:**
A transaction posted on 31 January at 11:59 PM local time stored in UTC appears as 1 February. Monthly summaries assign it to the wrong month, making totals inconsistent with bank statements.

**Prevention:**
- Store the date exactly as it appears on the bank statement as a `DATE` type (no time component, no timezone conversion). The statement date is the financial date of record.
- Monthly aggregations group by this stored date, not by any computed or converted timestamp.

**Phase mapping:** Data model phase, before any date-based queries are written.

---

### Pitfall 7: Treating Loan Repayments as Expenses

**What goes wrong:**
A home loan repayment of $2,500 consists of $1,800 principal and $700 interest. Only the $700 is a true expense. The $1,800 is an asset conversion (cash becomes equity). If the full $2,500 is counted as an expense, monthly totals are overstated and net worth calculation is wrong.

**Prevention:**
- Model loan repayments as a split transaction: interest component → expense category; principal component → balance sheet reduction (not an expense)
- Net worth view explicitly shows: assets (cash accounts) minus liabilities (outstanding loan balances) with both sides updated on each import

**Phase mapping:** Loan feature phase. The transaction classification model must accommodate this split before the first loan statement is imported.

---

### Pitfall 8: Reconciliation Discrepancy Accumulation Without Alerts

**What goes wrong:**
Small import errors — a missed transaction, a mis-parsed amount — accumulate silently over months. By the time the user notices, six months of data require auditing.

**Prevention:**
- After every import, compute: `previous_closing_balance + imported_debits - imported_credits == new_closing_balance`. Both balances must be parsed from the statement itself.
- If reconciliation fails, block the import from being finalised and show the discrepancy prominently. Do not allow the user to proceed without explicitly acknowledging the delta.

**Phase mapping:** Import pipeline phase, alongside deduplication.

---

### Pitfall 9: Scanned PDF / Image-Only Statements

**What goes wrong:**
Some banks produce PDF statements where the content is a scanned image with no embedded text layer. Standard PDF text extraction returns an empty string. The import silently produces zero transactions with no error message.

**Prevention:**
- After text extraction, check the character count. A statement covering 30 days with zero characters extracted is almost certainly image-only. Raise a specific error: "This PDF appears to be image-only — please export a digital statement from your bank's online portal."

**Phase mapping:** Import pipeline phase. The empty-extraction guard is a one-line check but must be present from the first parser.

---

### Pitfall 10: Net Worth Including Unverified Asset Values

**What goes wrong:**
The liability side (loan balances) is precise because it comes from statements. The asset side for property requires a user-entered estimate. Presenting net worth as a single precise figure without distinguishing verified from estimated values misleads users.

**Prevention:**
- Distinguish between verified balances (from parsed statements) and user-estimated values (property value) in both the data model and the UI.
- Display net worth with a visible note: "Property value is your estimate from [date]. Loan balances are from your most recent statement."
- Store the date the user last updated each estimated value so staleness is visible.

**Phase mapping:** Net worth / dashboard phase.

---

## Minor Pitfalls

---

### Pitfall 11: Case and Whitespace Inconsistency in Category Names

**Prevention:** Normalise all category names on write (trim whitespace, consistent casing). Enforce category selection from a controlled list rather than free-text entry.

---

### Pitfall 12: Large Statements Causing Parser Timeouts

**Prevention:** Parse PDFs in a background task, not synchronously in the request handler. Show import progress feedback. Annual summary statements can be large.

---

### Pitfall 13: No Audit Trail for Manual Corrections

**Prevention:** Store manual corrections as an overlay on top of imported data, not as mutations to the original parsed record. Original parsed values are immutable. On re-import, re-apply stored corrections automatically by deduplication key match.

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| First PDF parser written | Parser assumes one bank's structure (P1) | Design bank-adapter abstraction before writing any parser |
| First database schema | Floating-point money storage (P3) | Use integer cents from the first migration |
| First import pipeline | No deduplication (P2) | Dedup key is part of the schema, not an afterthought |
| First import pipeline | No reconciliation check (P8) | Reconciliation is a gate, not a log message |
| First import pipeline | Silent empty-extract on image PDFs (P9) | Zero-character guard added alongside first parser |
| Categorisation engine | Exact-match rules (P5) | Pattern/fuzzy matching is the initial design |
| Date handling | UTC conversion shifting dates (P6) | Store statement date as DATE, no timezone conversion |
| Loan feature | Full repayment treated as expense (P7) | Transaction split model designed before first loan import |
| Loan feature | Self-computed balance diverging from statement (P4) | Statement balance is anchor; local schedule is projection only |
| Net worth / dashboard | Mixing verified and estimated asset values (P10) | Verified vs estimated distinction in schema and UI from day one |
| Categorisation / UX | Uncorrectable manual edits (P13) | Immutable source + correction overlay pattern |
