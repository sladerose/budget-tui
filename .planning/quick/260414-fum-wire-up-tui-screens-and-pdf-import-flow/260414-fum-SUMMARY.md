---
phase: quick
plan: 260414-fum
subsystem: tui
tags: [tui, textual, screens, pdf-import, reporting, budget, transactions, rules]
key-files:
  created: []
  modified:
    - tui/screens/transactions.py
    - tui/screens/budget.py
    - tui/screens/reports.py
    - tui/screens/rules.py
    - tui/screens/accounts.py
decisions:
  - Used raw SQL (text()) for category name lookups in tui screens to avoid SQLAlchemy double-mapper registration when PYTHONPATH includes project root alongside backend package
metrics:
  duration: ~15 minutes
  completed: "2026-04-14T09:29:30Z"
  tasks_completed: 2
  tasks_total: 2
  files_changed: 5
---

# Quick Task 260414-fum: Wire Up TUI Screens and PDF Import Flow Summary

**One-liner:** Wired all 5 Textual TUI screens with real SQLite data via direct service calls and added PDF import with auto-detection on the Accounts screen.

## Tasks Completed

| # | Task | Commit | Files |
|---|------|--------|-------|
| 1 | Wire Transactions, Budget, Reports, Rules screens | dffa4cf | tui/screens/transactions.py, budget.py, reports.py, rules.py |
| 2 | Add PDF import flow to AccountsScreen | 848d686 | tui/screens/accounts.py |

## What Was Built

### Task 1 — Four TUI Screens Wired

**TransactionsScreen** (`tui/screens/transactions.py`): Loads 50 most-recent transactions via `TransactionService.list(limit=50)`. Displays Date, Description (truncated to 60 chars), Amount (R X,XXX.XX), Type (DEBIT/CREDIT), Category (looked up by ID). DB session closed in `finally`.

**BudgetScreen** (`tui/screens/budget.py`): Loads current-month budget vs actual via `ReportingService.get_budget_vs_actual(date.today())`. Columns: Category, Budget (R), Spent (R), Remaining (R). Remaining column uses `rich.text.Text` with green style if >= 0 and red if negative. Month label shown in a `Static` header above the table.

**ReportsScreen** (`tui/screens/reports.py`): Loads last 6 months of cash flow via `ReportingService.get_cash_flow_history(months=6)`. Columns: Month (e.g. "Apr 2026"), Income (R), Expenses (R), Net (R). Net column coloured green/red with Rich Text.

**RulesScreen** (`tui/screens/rules.py`): Loads all active category rules via `CategoryRuleService.list()`. Columns: Pattern, Category, Priority. Rows keyed by rule UUID. `cursor_type = "row"` for row selection. `d` keybinding calls `action_delete_rule()` which calls `CategoryRuleService.delete(UUID)` and removes the row from the DataTable.

### Task 2 — PDF Import on AccountsScreen

Refactored table-loading logic into `_load_accounts()`. Added an `Input` widget (id=`pdf-path`) for file path entry and a `Label` (id=`import-status`) for feedback below the accounts table. `on_input_submitted` reads the file from disk, calls `ImportService.import_pdf(account_id=None, ...)` for auto-detection, shows result inline, and calls `_load_accounts()` to refresh the table. Error cases handled: file not found, DuplicateFileError, ScannedPDFError, UnsupportedBankError, generic Exception. Input cleared after submission.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] SQLAlchemy double-mapper registration when importing Category ORM model**
- **Found during:** Task 1 verification
- **Issue:** The plan specified `from backend.app.models.category import Category` for category lookups. When PYTHONPATH includes the project root, SQLAlchemy registers the Category mapper twice — once as `backend.app.models.category.Category` and once as `app.models.category.Category` (via session module imports). This causes `InvalidRequestError: Table 'category' is already defined for this MetaData instance`.
- **Fix:** Replaced ORM model import with raw SQL `db.execute(text("SELECT id, name FROM category WHERE deleted_at IS NULL"))` which avoids triggering the mapper registration. Functionally equivalent since soft-delete is applied manually.
- **Files modified:** `tui/screens/transactions.py`, `tui/screens/rules.py`
- **Commit:** dffa4cf

## Known Stubs

None — all screens load real data from the SQLite database.

## Self-Check: PASSED

- tui/screens/transactions.py: FOUND
- tui/screens/budget.py: FOUND
- tui/screens/reports.py: FOUND
- tui/screens/rules.py: FOUND
- tui/screens/accounts.py: FOUND
- Commit dffa4cf: FOUND
- Commit 848d686: FOUND
