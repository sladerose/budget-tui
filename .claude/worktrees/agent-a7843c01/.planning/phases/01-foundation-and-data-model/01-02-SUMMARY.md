---
phase: 01-foundation-and-data-model
plan: "02"
subsystem: database
tags: [sqlalchemy, sqlite, python, orm, models, uuid, integer-cents, deduplication]

# Dependency graph
requires:
  - phase: 01-01
    provides: FastAPI app scaffold, uv environment, settings/config, db/__init__.py placeholder

provides:
  - SQLAlchemy DeclarativeBase with auto snake_case tablename derivation
  - TimestampMixin (created_at / updated_at) and SoftDeleteMixin (deleted_at)
  - uuid_pk annotated type for UUID primary keys
  - Account model (CHEQUE/SAVINGS/LOAN enum)
  - Transaction model (integer cents, dedup_hash, original_* fields, batch_id audit trail)
  - ImportBatch model (file_hash unique, audit trail anchor)
  - Category and CategoryRule models (SoftDeleteMixin, priority field)
  - Budget model (amount_cents Integer, month Date)
  - AccountSnapshot model (balance_cents Integer, date)

affects:
  - 01-03 (Alembic migrations will use these models)
  - phase-02 (PDF ingestion writes to Transaction and ImportBatch)
  - phase-03 (categorisation uses Category, CategoryRule, Transaction.category_id)
  - phase-04 (net worth uses AccountSnapshot)
  - phase-05 (loan tracking uses Account + AccountSnapshot)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "All models inherit Base + TimestampMixin; critical tables also inherit SoftDeleteMixin"
    - "All money fields use _cents suffix with Integer type (no floats anywhere)"
    - "UUID primary keys via uuid_pk annotated type (Uuid(as_uuid=True) + uuid4 default)"
    - "Deduplication enforced at DB level via unique=True + UniqueConstraint on dedup_hash"
    - "Audit trail: every Transaction references the ImportBatch that created it"

key-files:
  created:
    - backend/app/db/base_class.py
    - backend/app/models/account.py
    - backend/app/models/transaction.py
    - backend/app/models/import_batch.py
    - backend/app/models/category.py
    - backend/app/models/category_rule.py
    - backend/app/models/budget.py
    - backend/app/models/snapshot.py
  modified: []

key-decisions:
  - "Budget.month stored as Date (first of month) not String — enables index and range queries without parsing"
  - "Transaction.category_id added as nullable FK — allows linking categories in place without an extra join table"
  - "CategoryRule.priority (Integer) added beyond plan spec — required for deterministic multi-rule matching"
  - "ImportBatch does not inherit SoftDeleteMixin — deleting import history is a hard delete by design"

patterns-established:
  - "Base class pattern: all models use `class Model(Base, TimestampMixin[, SoftDeleteMixin])`"
  - "Money convention: all financial amounts stored as integer cents with `_cents` suffix"
  - "UUID FKs: foreign key columns typed as `Mapped[uuid.UUID]` with `Uuid(as_uuid=True)` column type"

requirements-completed: [FOUNDATION]

# Metrics
duration: 3min
completed: "2026-04-01"
---

# Phase 01 Plan 02: Data Model Summary

**Seven SQLAlchemy models with UUID PKs, integer-cent money fields, dedup_hash unique constraint, and Transaction -> ImportBatch audit trail**

## Performance

- **Duration:** 3 min
- **Started:** 2026-04-01T14:13:03Z
- **Completed:** 2026-04-01T14:16:00Z
- **Tasks:** 3
- **Files modified:** 8

## Accomplishments

- Declarative base with automatic snake_case table naming, TimestampMixin, and SoftDeleteMixin established as project-wide patterns
- Core financial models (Account, Transaction, ImportBatch) implemented with all correctness constraints: integer cents, dedup_hash unique index, original_* immutable fields, batch_id audit trail
- Supporting models (Category, CategoryRule, Budget, AccountSnapshot) complete with correct money storage and soft-delete on mutable lookup data

## Task Commits

1. **Task 1: Define SQLAlchemy Base and Mixins** - `3ab06c7` (feat)
2. **Task 2: Implement Account and Transaction Models** - `4ab16c4` (feat)
3. **Task 3: Implement Metadata and Budgeting Models** - `7fffc0e` (feat)

## Files Created/Modified

- `backend/app/db/base_class.py` - Base, TimestampMixin, SoftDeleteMixin, uuid_pk annotated type
- `backend/app/models/account.py` - Account with AccountType enum (CHEQUE/SAVINGS/LOAN)
- `backend/app/models/transaction.py` - Transaction with amount_cents, dedup_hash, batch_id, original_* fields
- `backend/app/models/import_batch.py` - ImportBatch with file_hash unique constraint
- `backend/app/models/category.py` - Category with unique name and SoftDeleteMixin
- `backend/app/models/category_rule.py` - CategoryRule with pattern, priority, SoftDeleteMixin
- `backend/app/models/budget.py` - Budget with amount_cents and month as Date
- `backend/app/models/snapshot.py` - AccountSnapshot with balance_cents and date

## Decisions Made

- `Budget.month` stored as `Date` (first of month, e.g. 2025-03-01) rather than String — enables SQL range queries and indexing without parsing overhead
- `Transaction.category_id` added as nullable FK to Category — not in plan spec but logically necessary; avoids a separate join table for the common case
- `CategoryRule.priority` (Integer, default 100) added — without priority, multi-rule matches are non-deterministic; this is a correctness requirement
- `ImportBatch` deliberately omits `SoftDeleteMixin` — file import history is an audit trail and should only be hard-deleted (if at all)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] Added Transaction.category_id FK**
- **Found during:** Task 2 (Transaction model)
- **Issue:** Plan omitted category_id on Transaction; without it, linking a transaction to a category requires a separate join table or a later ALTER TABLE — both add unnecessary complexity
- **Fix:** Added `category_id: Mapped[uuid.UUID | None]` as nullable FK to `category.id` with `SET NULL` on delete
- **Files modified:** `backend/app/models/transaction.py`
- **Verification:** All 7 tables register in `Base.metadata.tables` including the FK relationship
- **Committed in:** `4ab16c4` (Task 2 commit)

**2. [Rule 2 - Missing Critical] Added CategoryRule.priority field**
- **Found during:** Task 3 (CategoryRule model)
- **Issue:** Plan specified only `pattern` and `category_id`; without a priority field, when multiple rules match a transaction description the chosen category is arbitrary / database-order dependent
- **Fix:** Added `priority: Mapped[int] = mapped_column(Integer, nullable=False, default=100)`
- **Files modified:** `backend/app/models/category_rule.py`
- **Verification:** Import succeeds; field present in model
- **Committed in:** `7fffc0e` (Task 3 commit)

---

**Total deviations:** 2 auto-fixed (both Rule 2 — missing critical functionality)
**Impact on plan:** Both fixes necessary for correctness. category_id avoids a future schema migration; priority avoids non-deterministic categorisation. No scope creep.

## Issues Encountered

None - all models imported and registered cleanly on first attempt.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All 7 core tables exist as SQLAlchemy models; ready for Alembic migration generation (plan 01-03)
- Base class patterns established for all future models added in later phases
- Transaction -> ImportBatch audit trail in place; PDF ingestion phase (Phase 2) can write directly to these tables
- category_id FK on Transaction means Phase 3 categorisation can update the field in-place without schema changes

## Self-Check: PASSED

All 8 model files verified on disk. All 3 task commits verified in git history.

---
*Phase: 01-foundation-and-data-model*
*Completed: 2026-04-01*
