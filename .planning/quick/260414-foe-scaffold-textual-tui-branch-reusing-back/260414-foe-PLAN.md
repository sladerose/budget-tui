---
phase: quick
plan: 260414-foe
type: execute
wave: 1
depends_on: []
files_modified:
  - backend/pyproject.toml
  - tui/__init__.py
  - tui/__main__.py
  - tui/main.py
  - tui/screens/__init__.py
  - tui/screens/accounts.py
  - tui/screens/transactions.py
  - tui/screens/budget.py
  - tui/screens/reports.py
  - tui/screens/rules.py
  - tui/widgets/__init__.py
autonomous: true
must_haves:
  truths:
    - "Running `python -m tui` from project root launches a Textual app with tabbed navigation"
    - "Each tab renders a DataTable with domain-appropriate column headers"
    - "Pressing q quits the app"
    - "Each screen imports directly from backend.app.services (no HTTP)"
  artifacts:
    - path: "tui/main.py"
      provides: "Textual App entry point with TabbedContent"
    - path: "tui/screens/accounts.py"
      provides: "AccountsScreen with DataTable"
    - path: "tui/screens/transactions.py"
      provides: "TransactionsScreen with DataTable"
    - path: "tui/screens/budget.py"
      provides: "BudgetScreen with DataTable"
    - path: "tui/screens/reports.py"
      provides: "ReportsScreen stub"
    - path: "tui/screens/rules.py"
      provides: "RulesScreen with DataTable"
  key_links:
    - from: "tui/screens/*.py"
      to: "backend.app.services.*"
      via: "direct Python import (no HTTP)"
    - from: "tui/screens/*.py"
      to: "backend.app.db.session.SessionLocal"
      via: "session factory import for DB access"
---

<objective>
Scaffold a Textual TUI on a new `tui` git branch that reuses the existing backend service layer directly (no HTTP), providing tabbed navigation across five domain screens each with placeholder DataTables.

Purpose: Replace the React frontend with a Python TUI that shares the same process and DB session as the backend services, eliminating the API round-trip for a personal-use app.

Output: A runnable `python -m tui` app with 5 tabbed screens (Accounts, Transactions, Budget, Reports, Rules), each importing from `backend.app.services.*` and rendering a DataTable with correct column headers.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@CLAUDE.md
@backend/pyproject.toml
@backend/app/db/session.py
@backend/app/services/account_service.py
@backend/app/services/import_service.py
@backend/app/models/account.py
@backend/app/models/transaction.py
@backend/app/models/budget.py
@backend/app/models/category_rule.py

<interfaces>
<!-- Key types and contracts the executor needs. Extracted from codebase. -->

From backend/app/db/session.py:
```python
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
```

From backend/app/services/account_service.py:
```python
class AccountService:
    def __init__(self, db: Session) -> None: ...
    def list_with_balances(self) -> list[dict]: ...
    # Returns dicts with keys: id, name, type, institution, balance_cents, last_import_date
```

From backend/app/services/transaction_service.py:
```python
class TransactionService:
    def __init__(self, db: Session) -> None: ...
    # Provides transaction listing/filtering
```

From backend/app/services/budget_service.py:
```python
class BudgetService:
    def __init__(self, db: Session) -> None: ...
    # Provides budget CRUD and vs-actual comparisons
```

From backend/app/services/category_rule_service.py:
```python
class CategoryRuleService:
    def __init__(self, db: Session) -> None: ...
    # Provides category rule CRUD
```

From backend/app/services/reporting_service.py:
```python
class ReportingService:
    def __init__(self, db: Session) -> None: ...
    # Provides spending summaries and reports
```

Domain column headers (from models):
- Account: Name, Type, Institution, Identifier, Balance
- Transaction: Date, Description, Amount, Type, Category
- Budget: Category, Month, Amount
- CategoryRule: Pattern, Category, Priority
</interfaces>
</context>

<tasks>

<task type="auto">
  <name>Task 1: Create tui branch and add textual dependency</name>
  <files>backend/pyproject.toml</files>
  <action>
1. Run `git checkout -b tui` from the project root to create and switch to the new branch.
2. Edit `backend/pyproject.toml` — add `"textual>=0.80"` to the `dependencies` list (after the existing entries, before the closing bracket).
3. Run `cd backend && uv sync` to install textual into the environment.

Do NOT modify any other file. Do NOT touch any backend source code.
  </action>
  <verify>
    <automated>cd /home/slade/Documents/shared/Personal/Life/Budget && git branch --show-current | grep -q "^tui$" && cd backend && uv run python -c "import textual; print(textual.__version__)"</automated>
  </verify>
  <done>On branch `tui`, textual is installed and importable from the backend venv.</done>
</task>

<task type="auto">
  <name>Task 2: Scaffold tui package with App entry point and 5 domain screens</name>
  <files>
    tui/__init__.py
    tui/__main__.py
    tui/main.py
    tui/screens/__init__.py
    tui/screens/accounts.py
    tui/screens/transactions.py
    tui/screens/budget.py
    tui/screens/reports.py
    tui/screens/rules.py
    tui/widgets/__init__.py
  </files>
  <action>
All files created under `tui/` at the PROJECT ROOT (not inside `backend/`).

**tui/__init__.py** — Empty file.

**tui/__main__.py** — Enables `python -m tui`:
```python
"""Allow running as `python -m tui` from project root."""
from tui.main import BudgetApp

app = BudgetApp()
app.run()
```

**tui/main.py** — Main Textual App:
- Import `App` from `textual.app`, `TabbedContent` and `TabPane` from `textual.widgets`
- Import all 5 screen widgets from `tui.screens`
- Class `BudgetApp(App)` with:
  - `TITLE = "Household Budget"`
  - `CSS_PATH = None` (no external CSS yet)
  - `BINDINGS = [("q", "quit", "Quit")]`
  - `compose()` method yielding a `TabbedContent` containing 5 `TabPane` children:
    - TabPane("Accounts", AccountsScreen())
    - TabPane("Transactions", TransactionsScreen())
    - TabPane("Budget", BudgetScreen())
    - TabPane("Reports", ReportsScreen())
    - TabPane("Rules", RulesScreen())
- Add `if __name__ == "__main__":` block that creates and runs BudgetApp

**tui/screens/__init__.py** — Re-export all 5 screen widgets:
```python
from tui.screens.accounts import AccountsScreen
from tui.screens.transactions import TransactionsScreen
from tui.screens.budget import BudgetScreen
from tui.screens.reports import ReportsScreen
from tui.screens.rules import RulesScreen
```

**tui/widgets/__init__.py** — Empty file (placeholder for future custom widgets).

**Each screen file** (`accounts.py`, `transactions.py`, `budget.py`, `reports.py`, `rules.py`) follows this pattern:
- Subclass `textual.widgets.Static` (NOT `textual.screen.Screen` — these are widgets composed inside TabPanes, not standalone screens)
- Import the corresponding service from `backend.app.services.*`
- Import `SessionLocal` from `backend.app.db.session`
- Create a `DataTable` in `compose()` with domain-specific column headers
- In `on_mount()`, get a session from `SessionLocal()`, instantiate the service, call a list method, populate the DataTable rows, then close the session. Wrap in try/finally to ensure session cleanup. If the DB has no data or the call fails, just leave the table empty (no crash).
- Include a module-level docstring explaining what the screen will eventually do

Specific column headers per screen:

**accounts.py** — `AccountsScreen(Static)`:
- Docstring: "Accounts screen — lists all household bank accounts with current balances."
- Imports: `AccountService` from `backend.app.services.account_service`
- DataTable columns: "Name", "Type", "Institution", "Identifier", "Balance"
- on_mount: calls `AccountService(db).list_with_balances()`, populates rows formatting balance_cents as Rands (divide by 100, format with 2 decimals prefixed with "R")

**transactions.py** — `TransactionsScreen(Static)`:
- Docstring: "Transactions screen — lists recent transactions with filtering and search."
- Imports: `TransactionService` from `backend.app.services.transaction_service`
- DataTable columns: "Date", "Description", "Amount", "Type", "Category"
- on_mount: placeholder — add columns only, no data loading yet (TransactionService.list may need query params). Leave a `# TODO: load transactions with pagination/filtering` comment.

**budget.py** — `BudgetScreen(Static)`:
- Docstring: "Budget screen — shows monthly budget targets vs actual spending by category."
- Imports: `BudgetService` from `backend.app.services.budget_service`
- DataTable columns: "Category", "Month", "Budget (R)", "Actual (R)", "Remaining (R)"
- on_mount: placeholder — add columns only, `# TODO: load budget vs actual for current month`

**reports.py** — `ReportsScreen(Static)`:
- Docstring: "Reports screen — spending summaries, trends, and net worth over time."
- Imports: `ReportingService` from `backend.app.services.reporting_service`
- DataTable columns: "Period", "Income (R)", "Expenses (R)", "Net (R)"
- on_mount: placeholder — add columns only, `# TODO: load reporting data`

**rules.py** — `RulesScreen(Static)`:
- Docstring: "Rules screen — manage auto-categorisation rules for transaction descriptions."
- Imports: `CategoryRuleService` from `backend.app.services.category_rule_service`
- DataTable columns: "Pattern", "Category", "Priority"
- on_mount: placeholder — add columns only, `# TODO: load category rules`

IMPORTANT: Do NOT delete or modify the `frontend/` directory. Do NOT touch any existing backend files.
  </action>
  <verify>
    <automated>cd /home/slade/Documents/shared/Personal/Life/Budget && PYTHONPATH=. uv run --directory backend python -c "
from tui.main import BudgetApp
from tui.screens import AccountsScreen, TransactionsScreen, BudgetScreen, ReportsScreen, RulesScreen
print('All imports OK')
assert hasattr(BudgetApp, 'BINDINGS')
assert any(b[0] == 'q' for b in BudgetApp.BINDINGS)
print('Bindings OK')
print('PASS')
"</automated>
  </verify>
  <done>
- `tui/` directory exists at project root with all 10 files
- `python -m tui` is runnable (launches the TUI app)
- Each screen imports its service from `backend.app.services.*` and `SessionLocal` from `backend.app.db.session`
- Each screen has a DataTable with domain-appropriate columns
- Each screen has a docstring explaining future purpose
- `frontend/` directory is untouched
  </done>
</task>

<task type="auto">
  <name>Task 3: Commit scaffold and verify runnable</name>
  <files>None (git operations only)</files>
  <action>
1. Stage all new/modified files: `git add backend/pyproject.toml tui/`
2. Commit with message: `feat(tui): scaffold Textual TUI with tabbed domain screens`
3. Verify the app launches without error by running a headless smoke test:
   ```
   cd /home/slade/Documents/shared/Personal/Life/Budget
   PYTHONPATH=. uv run --directory backend python -c "
   import asyncio
   from tui.main import BudgetApp
   app = BudgetApp()
   async def smoke():
       async with app.run_test() as pilot:
           # Verify app is running and has tabs
           assert app.title == 'Household Budget'
           await pilot.press('q')
   asyncio.run(smoke())
   print('Smoke test PASS')
   "
   ```

If the smoke test fails, fix the issue before committing (likely import path or Textual API usage). The `run_test()` method is Textual's built-in headless testing — no terminal needed.
  </action>
  <verify>
    <automated>cd /home/slade/Documents/shared/Personal/Life/Budget && git log --oneline -1 | grep -q "scaffold Textual TUI" && echo "PASS"</automated>
  </verify>
  <done>Branch `tui` has a commit with the full scaffold. App launches headlessly without errors.</done>
</task>

</tasks>

<verification>
1. `git branch --show-current` returns `tui`
2. `PYTHONPATH=. uv run --directory backend python -c "from tui.main import BudgetApp; print('OK')"` succeeds
3. `ls tui/screens/` shows accounts.py, transactions.py, budget.py, reports.py, rules.py
4. `grep -r "from backend.app.services" tui/screens/` shows imports in all 5 screen files
5. `grep -r "SessionLocal" tui/screens/` shows session import in all 5 screen files
6. `ls frontend/` still exists and is untouched
7. `git log --oneline -3` shows the scaffold commit on `tui` branch
</verification>

<success_criteria>
- Branch `tui` exists and is checked out
- `textual>=0.80` is in `backend/pyproject.toml` dependencies and installed
- `python -m tui` launches a tabbed Textual app with 5 tabs (Accounts, Transactions, Budget, Reports, Rules)
- Pressing `q` quits the app
- Each screen widget contains a DataTable with domain-correct column headers
- Each screen imports directly from `backend.app.services.*` (no HTTP layer)
- `frontend/` directory is completely untouched
- All changes committed on the `tui` branch
</success_criteria>

<output>
After completion, create `.planning/quick/260414-foe-scaffold-textual-tui-branch-reusing-back/260414-foe-SUMMARY.md`
</output>
