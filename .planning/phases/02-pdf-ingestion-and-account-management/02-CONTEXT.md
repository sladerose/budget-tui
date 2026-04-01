# Phase 02: PDF Ingestion and Account Management - Context

**Gathered:** 2026-04-01
**Status:** Ready for planning

<domain>
## Phase Boundary

Users can upload PDF bank statements for any supported household account and have transactions extracted, deduplicated, and stored. The FNB bank adapter is fully working. The adapter interface is designed to support all major South African banks (Absa, Standard Bank, Nedbank, Capitec, etc.) — additional parsers added in future phases when sample PDFs are available. Accounts are managed manually before import. The unified account list shows all household accounts grouped by type with current balance.

</domain>

<decisions>
## Implementation Decisions

### Bank Parser / Adapter Pattern
- **D-01:** FNB adapter only in Phase 2 — FNB Premier Current Account is the only bank with sample PDFs available. Write the FNB parser and establish the adapter interface so other banks slot in later.
- **D-02:** All major South African banks in scope eventually — FNB, Absa, Standard Bank, Nedbank, Capitec. No sample PDFs for non-FNB banks yet; add those adapters in a future phase when samples are available.
- **D-03:** Unrecognised bank format → reject with clear error — "Unsupported bank format" returned to the user. No best-effort generic parsing.
- **D-04:** Adapter interface must be clean enough for new banks to be added without touching existing code — registry pattern or similar.

### Account Setup Flow
- **D-05:** Manual account creation before upload — User creates accounts (name, type, institution) via a form. No auto-detect from PDF.
- **D-06:** User selects account at upload time — Upload form shows a dropdown of existing accounts. User picks the account, then uploads the PDF. Explicit, no guessing.
- **D-07:** Account types: CHEQUE, SAVINGS, LOAN — matches the `AccountType` enum already in the model.

### Import Response & Feedback
- **D-08:** Import result shows counts + reconciliation summary — e.g. "47 added, 3 skipped (duplicates). Opening balance R12,450 → closing R11,230 — reconciled." No full transaction preview required.
- **D-09:** Balance reconciliation failure → warn but allow — Import succeeds even if opening + credits − debits ≠ closing balance. A clear warning is shown to the user with the discrepancy amount. Data is stored.
- **D-10:** Scanned/image-only PDF → reject with clear error (IMPT-05) — Return a user-readable error, do not silently import zero transactions.

### Account List UI
- **D-11:** Accounts grouped by type — Sections: Transaction Accounts, Savings Accounts, Loans.
- **D-12:** Per-account display: name, balance, institution, last import date.

### Claude's Discretion
- Deduplication key design (already decided in Phase 1 model — `dedup_hash` on `transaction`)
- Exact pdfplumber extraction strategy for FNB (column positions, page crops)
- API endpoint shape for upload (multipart form, response schema)
- Frontend component structure for account list and upload form

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Context
- `.planning/PROJECT.md` — Core value, constraints, evolution rules
- `.planning/REQUIREMENTS.md` — Full v1 requirements, Phase 2 IDs: IMPT-01–05, ACCT-01–05
- `.planning/ROADMAP.md` — Phase 2 goal and success criteria

### Prior Phase Decisions
- `.planning/phases/01-foundation-and-data-model/01-CONTEXT.md` — Architecture decisions (layered services/repo, integer cents, API key auth, CORS)

### Existing Models (read before planning data layer)
- `backend/app/models/account.py` — Account model (AccountType enum: CHEQUE/SAVINGS/LOAN, institution field)
- `backend/app/models/import_batch.py` — ImportBatch model (file_hash unique, account_id FK)
- `backend/app/models/transaction.py` — Transaction model (dedup_hash unique, amount_cents integer, original_* fields)
- `backend/app/models/snapshot.py` — AccountSnapshot model (balance_cents per import)

### Stack Reference
- `.planning/research/STACK.md` — pdfplumber as primary parser (see PDF Parsing section)
- `.planning/research/PITFALLS.md` — Deduplication, money arithmetic pitfalls

### Sample Statements
- `FNB Bank Statements/` — FNB Premier Current Account PDFs (use for parser development and testing)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `backend/app/db/base_class.py` — Base class with TimestampMixin, SoftDeleteMixin, uuid_pk
- `backend/app/api/deps.py` — API key dependency (reuse for all new endpoints)
- `backend/app/db/session.py` — Session factory (reuse for all repository operations)
- `backend/app/models/` — All 7 models already defined and migrated

### Established Patterns
- Layered architecture: `api/` routes → `services/` domain logic → `repository/` data access
- Integer cents for all monetary values — conversion at API boundary via Pydantic schemas
- UUID primary keys on all models
- `X-API-Key` header auth via `deps.py` dependency

### Integration Points
- `backend/app/api/` — New routers for `/accounts` and `/import` endpoints
- `backend/app/services/` — ImportService (orchestrates parsing + dedup + storage), AccountService
- `backend/app/repository/` — AccountRepository, TransactionRepository, ImportBatchRepository
- `frontend/src/` — Account list page, upload form component

</code_context>

<specifics>
## Specific Ideas

- FNB Bank Statements are in `FNB Bank Statements/` at the project root — use these as real test fixtures when developing the FNB parser.
- The `dedup_hash` field on Transaction is already designed for deduplication (Phase 1 decision) — the parser must populate it consistently.
- Amounts in South African Rand (ZAR) — store as integer cents (e.g. R12,450.00 → 1245000).
- The `institution` field on Account (e.g. "FNB") should drive adapter selection at import time.

</specifics>

<deferred>
## Deferred Ideas

- Absa, Standard Bank, Nedbank, Capitec parsers — in scope eventually, deferred until sample PDFs are available.
- CSV import — v2 requirement (IMPT-V2-01), out of scope for Phase 2.
- OCR for scanned PDFs — v2 requirement (IMPT-V2-02), Phase 2 rejects scanned PDFs with a clear error.

</deferred>

---

*Phase: 02-pdf-ingestion-and-account-management*
*Context gathered: 2026-04-01*
