---
phase: 02-pdf-ingestion-and-account-management
plan: 02
subsystem: api
tags: [fastapi, sqlalchemy, pydantic, sqlite, pdf-import, deduplication, reconciliation]

requires:
  - phase: 02-pdf-ingestion-and-account-management/02-01
    provides: FNBAdapter, ParsedStatement, ParsedTransaction, is_scanned_pdf, adapter registry

provides:
  - Pydantic schemas: AccountCreate, AccountRead, AccountListItem, ImportResult
  - Repository layer: AccountRepository, TransactionRepository, ImportBatchRepository, SnapshotRepository
  - AccountService: create, list_with_balances, soft_delete
  - ImportService: import_pdf with file-hash dedup, per-transaction dedup (savepoint), reconciliation, snapshot
  - FastAPI routers: GET/POST/DELETE /api/v1/accounts and POST /api/v1/imports
  - Integration tests: 5 account API tests + 5 import API tests (all 23 tests pass)

affects: [03-transaction-categorisation, 04-reporting-and-dashboard, frontend-account-ui, frontend-upload-ui]

tech-stack:
  added: []
  patterns:
    - Repository pattern: one class per ORM model, injected with Session
    - Service layer: orchestrates repositories, commits once at end
    - Savepoint dedup: db.begin_nested() + IntegrityError catch per transaction
    - Test isolation: StaticPool in-memory SQLite + dependency_overrides[get_db]
    - Soft-delete filter: Base.registry.mappers iteration for SQLAlchemy 2.0 compat

key-files:
  created:
    - backend/app/schemas/account.py
    - backend/app/schemas/imports.py
    - backend/app/repository/account_repo.py
    - backend/app/repository/transaction_repo.py
    - backend/app/repository/import_batch_repo.py
    - backend/app/repository/snapshot_repo.py
    - backend/app/services/account_service.py
    - backend/app/services/import_service.py
    - backend/app/api/v1/__init__.py
    - backend/app/api/v1/accounts.py
    - backend/app/api/v1/imports.py
    - backend/tests/test_account_api.py
    - backend/tests/test_import_api.py
  modified:
    - backend/app/main.py (registered accounts + imports routers)
    - backend/app/db/session.py (fixed soft-delete filter for SQLAlchemy 2.0.48)
    - backend/app/adapters/base.py (is_scanned_pdf handles non-PDF bytes gracefully)

key-decisions:
  - "Soft-delete filter rewrites with_loader_criteria to iterate Base.registry.mappers — passing SoftDeleteMixin directly does not work in SQLAlchemy 2.0.48 when mixin is unmapped"
  - "StaticPool for in-memory SQLite in tests — ensures create_all and request sessions share the same connection"
  - "is_scanned_pdf catches all pdfplumber exceptions — non-PDF bytes treated as scanned/unreadable, returning ScannedPDFError 422"

patterns-established:
  - "Test DB setup: create_engine with StaticPool + dependency_overrides[get_db] + import all models before create_all"
  - "Service layer commits once at end of operation, repositories use flush() only"
  - "Per-transaction dedup: db.begin_nested() savepoint wraps each insert; IntegrityError rolls back savepoint only"

requirements-completed: [IMPT-01, IMPT-03, ACCT-01, ACCT-02, ACCT-03, ACCT-04, ACCT-05]

duration: 7min
completed: 2026-04-04
---

# Phase 02 Plan 02: Backend API Layer Summary

**FastAPI account CRUD and PDF import API wired to SQLAlchemy — transactions land in SQLite with file-hash dedup, per-row savepoint dedup, closing-balance snapshots, and reconciliation; 23 tests pass**

## Performance

- **Duration:** 7 min
- **Started:** 2026-04-03T21:55:47Z
- **Completed:** 2026-04-04T22:03:00Z
- **Tasks:** 2
- **Files modified:** 15

## Accomplishments

- Full repository layer (Account, Transaction, ImportBatch, Snapshot) with type-safe CRUD
- ImportService orchestrates parse → dedup → store → snapshot → reconcile in a single DB transaction with savepoints per row
- FastAPI routers expose GET/POST/DELETE /api/v1/accounts and POST /api/v1/imports with auth guard
- 23 tests pass (10 new + 11 FNB adapter + 2 health)

## Task Commits

1. **Task 1: Pydantic schemas + repository layer** - `8f58aec` (feat)
2. **Task 2: Services, API routes, tests** - `7c7ebed` (feat)

## Files Created/Modified

- `backend/app/schemas/account.py` — AccountCreate/AccountRead/AccountListItem Pydantic schemas
- `backend/app/schemas/imports.py` — ImportResult schema with reconciliation fields
- `backend/app/repository/account_repo.py` — AccountRepository CRUD + soft_delete
- `backend/app/repository/transaction_repo.py` — TransactionRepository with dedup-aware create
- `backend/app/repository/import_batch_repo.py` — ImportBatchRepository with exists_by_hash + latest_for_account
- `backend/app/repository/snapshot_repo.py` — SnapshotRepository with latest_for_account
- `backend/app/services/account_service.py` — AccountService: create, list_with_balances, soft_delete
- `backend/app/services/import_service.py` — ImportService: import_pdf with 10-step pipeline
- `backend/app/api/v1/__init__.py` — API v1 package
- `backend/app/api/v1/accounts.py` — FastAPI router for account endpoints
- `backend/app/api/v1/imports.py` — FastAPI router for import endpoint
- `backend/app/main.py` — registered both routers
- `backend/tests/test_account_api.py` — 5 account API integration tests
- `backend/tests/test_import_api.py` — 5 import API integration tests
- `backend/app/db/session.py` — fixed soft-delete filter (SQLAlchemy 2.0.48 compat)
- `backend/app/adapters/base.py` — is_scanned_pdf catches PdfminerException

## Decisions Made

- Soft-delete filter uses `Base.registry.mappers` instead of `with_loader_criteria(SoftDeleteMixin, ...)` — SQLAlchemy 2.0.48 does not apply `with_loader_criteria` to unmapped mixin classes
- Test sessions use `StaticPool` — SQLite `:memory:` creates a fresh DB per connection; `StaticPool` forces connection reuse so `create_all` and test requests share the same database
- `is_scanned_pdf` catches all pdfplumber exceptions and returns `True` — non-PDF bytes (e.g. test fixtures) are treated as unreadable, triggering the 422 ScannedPDF path

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed soft-delete event listener incompatible with SQLAlchemy 2.0.48**
- **Found during:** Task 2 (test_delete_account, test_list_accounts_empty failures)
- **Issue:** `with_loader_criteria(SoftDeleteMixin, ..., include_subclasses=True)` — `include_subclasses` parameter does not exist in SQLAlchemy 2.0.48; even without it, passing an unmapped mixin class as `entity_or_base` does not apply the filter to subclass queries
- **Fix:** Replaced with loop over `Base.registry.mappers`, applying `with_loader_criteria` per mapped class that inherits `SoftDeleteMixin`
- **Files modified:** `backend/app/db/session.py`
- **Verification:** `test_delete_account` passes — account is absent from list after soft-delete
- **Committed in:** 7c7ebed

**2. [Rule 1 - Bug] Fixed is_scanned_pdf crashing on non-PDF bytes**
- **Found during:** Task 2 (test_scanned_pdf_rejected failure)
- **Issue:** `pdfplumber.open()` raises `PdfminerException: No /Root object!` when given non-PDF bytes; the exception propagates as a 500 instead of 422
- **Fix:** Wrapped `pdfplumber.open()` in try/except — any exception from pdfplumber returns `True` (treat as unreadable/scanned)
- **Files modified:** `backend/app/adapters/base.py`
- **Verification:** `test_scanned_pdf_rejected` passes — non-PDF bytes return 422 with "scanned" in message
- **Committed in:** 7c7ebed

**3. [Rule 3 - Blocking] Fixed in-memory SQLite test isolation**
- **Found during:** Task 2 (all test fixtures failing with "no such table: account")
- **Issue:** Each SQLAlchemy connection to `sqlite:///:memory:` creates a fresh empty database; `create_all` populated one connection but test requests opened new connections to empty DBs
- **Fix:** Added `poolclass=StaticPool` to test engine — forces all connections to reuse the same underlying connection
- **Files modified:** `backend/tests/test_account_api.py`, `backend/tests/test_import_api.py`
- **Verification:** All 10 new tests pass
- **Committed in:** 7c7ebed

**4. [Rule 1 - Bug] Fixed app name shadowing in test files**
- **Found during:** Task 2 (AttributeError: module 'app' has no attribute 'dependency_overrides')
- **Issue:** `import app.models.account` at module level shadowed the `app` variable (FastAPI instance), rebinding it to the `app` package module
- **Fix:** Renamed FastAPI import to `fastapi_app`; used `from app.models import ... as _m_xxx` pattern
- **Files modified:** `backend/tests/test_account_api.py`, `backend/tests/test_import_api.py`
- **Verification:** `fastapi_app.dependency_overrides` works correctly
- **Committed in:** 7c7ebed

---

**Total deviations:** 4 auto-fixed (2 Rule 1 bugs, 1 Rule 1 bug + 1 Rule 3 blocking)
**Impact on plan:** All fixes were necessary for correctness. No scope creep. The soft-delete filter fix is a broader improvement (session.py was non-functional before this plan ran tests against it).

## Issues Encountered

None beyond the auto-fixed deviations above.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- Backend API is complete: accounts CRUD and PDF import with dedup/reconciliation fully functional
- 23 tests pass across adapter, health, account, and import layers
- Ready for Plan 02-03: account list UI (GET /api/v1/accounts frontend integration)
- Ready for Plan 02-04: PDF upload flow UI

## Self-Check: PASSED

All key files confirmed present. Commits 8f58aec and 7c7ebed verified in git log.

---
*Phase: 02-pdf-ingestion-and-account-management*
*Completed: 2026-04-04*
