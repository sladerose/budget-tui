---
phase: 02-pdf-ingestion-and-account-management
plan: "01"
subsystem: pdf-parsing
tags: [pdfplumber, pdf, bank-statement, adapter-pattern, python, decimal, dateutil]

requires:
  - phase: 01-foundation-and-data-model
    provides: Transaction model with TransactionType enum, AccountSnapshot with balance_cents integer pattern

provides:
  - BankAdapter ABC with can_parse/parse interface
  - ParsedTransaction and ParsedStatement dataclasses
  - ScannedPDFError, UnsupportedBankError, DuplicateFileError exceptions
  - is_scanned_pdf() heuristic helper
  - parse_balance_str() balance string converter
  - FNBAdapter — FNB Premier Current Account PDF parser verified against 12 real statements
  - ADAPTER_REGISTRY dict + get_adapter() factory function
  - Integration tests: 11 tests, all passing

affects:
  - 02-02 (ImportService uses FNBAdapter to parse uploaded PDFs)
  - All future bank adapters (Absa, Standard Bank, Nedbank, Capitec)

tech-stack:
  added: []
  patterns:
    - "Adapter registry pattern: ADAPTER_REGISTRY dict maps uppercase institution name to adapter class"
    - "Word-coordinate extraction: pdfplumber extract_words() with x0 column boundaries instead of extract_text() or extract_table()"
    - "Year inference for DD Mon dates: try period_end.year, if < period_start use period_start.year, if > period_end try period_start.year within range"
    - "Integer cents only: all financial amounts use Decimal for parsing then int(Decimal * 100), never float"
    - "Worktree-safe fixture paths: use git rev-parse --git-common-dir to locate real project root across worktree boundary"

key-files:
  created:
    - backend/app/adapters/__init__.py
    - backend/app/adapters/base.py
    - backend/app/adapters/fnb.py
    - backend/tests/test_fnb_adapter.py
  modified: []

key-decisions:
  - "Word-coordinate extraction chosen over extract_text() or extract_table() — FNB PDFs use text-alignment columns without drawn borders; x0 ranges confirmed from real PDF inspection"
  - "Year inference algorithm extended with upper-bound check — original RESEARCH.md algorithm (< period_start → use period_start.year) was insufficient; also need: if > period_end → try period_start.year if in range. Required for Dec-Jan year-boundary statements (Dec dates were wrongly getting year+1)"
  - "Worktree-aware PDF path resolution in tests — git worktrees resolve __file__ to worktree path; used git rev-parse --git-common-dir to find real project root where PDFs live"

patterns-established:
  - "Bank adapter interface: implement BankAdapter ABC with can_parse(first_page_text) + parse(pdf_bytes) → ParsedStatement"
  - "New adapter registration: add entry to ADAPTER_REGISTRY in adapters/__init__.py only — no other code changes needed (D-04)"
  - "Financial arithmetic: always Decimal(str), multiply by 100, cast to int — never float"
  - "Row clustering: group words by top value within ±3 points tolerance"

requirements-completed: [IMPT-02, IMPT-05, IMPT-04]

duration: 4min
completed: 2026-04-03
---

# Phase 02 Plan 01: Bank Adapter Interface and FNB Parser Summary

**pdfplumber word-coordinate FNB parser with BankAdapter ABC, Cr/Dr transaction classification, year-boundary date inference, and exact reconciliation across all 12 real statements**

## Performance

- **Duration:** 4 min
- **Started:** 2026-04-03T21:17:27Z
- **Completed:** 2026-04-03T21:21:27Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- FNBAdapter parses all 12 real FNB Premier Current Account PDFs with exact reconciliation (opening + credits - debits = closing balance) on every statement
- Year-boundary handling confirmed working on statement 50 (Dec 2025 to Jan 2026): 77 December transactions correctly dated 2025, 66 January transactions correctly dated 2026
- Adapter registry pattern established: ADAPTER_REGISTRY dict + get_adapter() factory enables adding new banks without modifying dispatch logic (D-04)
- 11 integration tests all passing, including reconciliation, year-boundary, scanned PDF detection, registry, and can_parse

## Task Commits

1. **Task 1: Create adapter interface and FNB parser** - `08fff21` (feat)
2. **Task 2: Test FNB adapter against real PDFs** - `f7b3ece` (test)

## Files Created/Modified

- `backend/app/adapters/__init__.py` - ADAPTER_REGISTRY, get_adapter() factory, __all__ exports
- `backend/app/adapters/base.py` - BankAdapter ABC, ParsedTransaction/ParsedStatement dataclasses, ScannedPDFError/UnsupportedBankError/DuplicateFileError, is_scanned_pdf(), parse_balance_str()
- `backend/app/adapters/fnb.py` - FNBAdapter implementing BankAdapter; word-coordinate extraction with x0 column boundaries; year inference with upper-bound guard; fee-only row → "Bank Charge"
- `backend/tests/test_fnb_adapter.py` - 11 integration tests using real PDFs; worktree-safe path resolution via git rev-parse

## Decisions Made

- **Year inference algorithm extended:** The RESEARCH.md algorithm only handled the lower-bound case (candidate < period_start → use period_start.year). Testing against statement 50 revealed a second case: Dec transactions in a Dec-Jan statement were assigned year+1 (2026) because 2026-12-30 > period_start (2025-12-15). Added upper-bound guard: if candidate > period_end, try period_start.year and use it if within [period_start, period_end].
- **Worktree-aware fixture paths in tests:** Git worktrees place test files inside `.claude/worktrees/<id>/backend/tests/`, so `__file__.parent.parent.parent` resolves to the worktree root, not the actual project root where the PDFs live. Fixed by using `git rev-parse --git-common-dir` to locate the real .git directory and derive the project root from its parent.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Year inference algorithm insufficient for year-boundary statements**

- **Found during:** Task 1 (FNB parser implementation) — discovered during functional testing against statement 50
- **Issue:** The RESEARCH.md year inference algorithm (try period_end.year; if < period_start use period_start.year) only handled one boundary case. December transactions in the Dec-Jan year-boundary statement were incorrectly assigned year+1: "30 Dec" → 2026-12-30, which is > period_start (2025-12-15) so it wasn't corrected. All 77 December transactions were wrongly dated 2026.
- **Fix:** Added upper-bound guard to `_infer_year()`: if candidate > period_end, try period_start.year and accept it only if within [period_start, period_end]. Verified all Dec dates → 2025, Jan dates → 2026, reconciliation still exact.
- **Files modified:** backend/app/adapters/fnb.py
- **Verification:** Statement 50 now yields years {2025, 2026}; reconciliation passes; all 11 tests pass
- **Committed in:** 08fff21 (Task 1 commit)

**2. [Rule 3 - Blocking] Worktree-safe PDF path resolution in tests**

- **Found during:** Task 2 (test implementation) — 8 test fixture errors on first run
- **Issue:** PDF path computed as `Path(__file__).parent.parent.parent / "FNB Bank Statements"` resolved to the worktree root (`.claude/worktrees/agent-a7843c01/`), not the actual project root where PDFs live. FileNotFoundError on all PDF-dependent tests.
- **Fix:** Added `_find_project_root()` helper in test file using `git rev-parse --git-common-dir` subprocess call to find the .git common directory; project root = parent of common dir. Falls back to 3-levels-up for non-worktree runs.
- **Files modified:** backend/tests/test_fnb_adapter.py
- **Verification:** All 11 tests pass after fix; PDF paths resolve correctly in worktree context
- **Committed in:** f7b3ece (Task 2 commit)

---

**Total deviations:** 2 auto-fixed (1 bug in year inference, 1 blocking path resolution issue)
**Impact on plan:** Both fixes were required for correctness. No scope creep.

## Issues Encountered

- Initial pdfplumber word inspection was needed to confirm actual x-coordinate column boundaries before implementing the parser. The RESEARCH.md values (DATE_DAY x0 < 30) were close but actual measurements from real PDFs showed DATE_DAY x0 < 25 and DATE_MONTH x0 < 36. Used actual measurements.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- FNBAdapter is the core data extraction primitive; ready for ImportService (plan 02-02)
- BankAdapter ABC + ADAPTER_REGISTRY are the extension points for future banks (Absa, Standard Bank, etc.)
- 11 tests provide a regression suite protecting FNB parsing correctness going forward

---
*Phase: 02-pdf-ingestion-and-account-management*
*Completed: 2026-04-03*

## Self-Check: PASSED

- backend/app/adapters/__init__.py — FOUND
- backend/app/adapters/base.py — FOUND
- backend/app/adapters/fnb.py — FOUND
- backend/tests/test_fnb_adapter.py — FOUND
- .planning/phases/02-pdf-ingestion-and-account-management/02-01-SUMMARY.md — FOUND
- Task 1 commit 08fff21 — VERIFIED
- Task 2 commit f7b3ece — VERIFIED
