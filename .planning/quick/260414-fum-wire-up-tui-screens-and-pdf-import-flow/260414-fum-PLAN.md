---
phase: quick
plan: 260414-fum
type: execute
wave: 1
depends_on: []
files_modified:
  - tui/screens/transactions.py
  - tui/screens/budget.py
  - tui/screens/reports.py
  - tui/screens/rules.py
  - tui/screens/accounts.py
autonomous: true
---

<objective>
Wire up the 4 stub TUI screens (Transactions, Budget, Reports, Rules) with real backend service data, and add a PDF import flow to the Accounts screen.

Purpose: Turn the scaffolded TUI from empty stubs into a functional read-only dashboard with one write action (PDF import).
Output: All 5 TUI screens load and display real data from the SQLite DB via direct Python service calls.
</objective>

<execution_context>
@.planning/quick/260414-fum-wire-up-tui-screens-and-pdf-import-flow/260414-fum-PLAN.md
</execution_context>

<context>
@tui/main.py
@tui/screens/accounts.py (reference pattern — already wired up)
@backend/app/db/session.py (SessionLocal factory)

<interfaces>
<!-- Service method signatures the executor MUST call. Extracted from codebase. -->

From backend/app/services/transaction_service.py:
```python
class TransactionService:
    def __init__(self, db: Session) -> None: ...

    def list(
        self,
        *,
        account_id: uuid.UUID | None = None,
        category_id: uuid.UUID | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Transaction]:
        """Returns Transaction ORM objects. Key fields:
           .date (Date), .description (str), .amount_cents (int),
           .type (TransactionType enum: "DEBIT"/"CREDIT"),
           .category_id (UUID | None) — NO relationship to Category on model
        """
```

From backend/app/services/reporting_service.py:
```python
class ReportingService:
    def __init__(self, db: Session) -> None: ...

    def get_budget_vs_actual(self, month: date) -> list[BudgetVsActual]:
        """Returns list of BudgetVsActual pydantic objects:
           .category_id (UUID), .category_name (str), .budget_cents (int),
           .actual_cents (int), .variance_cents (int)
        """

    def get_income_vs_expenses(self, month: date) -> IncomeVsExpenses:
        """Returns IncomeVsExpenses pydantic object:
           .month (date), .income_cents (int), .expenses_cents (int),
           .net_savings_cents (int)
        """

    def get_cash_flow_history(self, months: int = 12) -> list[IncomeVsExpenses]:
        """Returns list of IncomeVsExpenses for last N months, chronological order."""
```

From backend/app/services/category_rule_service.py:
```python
class CategoryRuleService:
    def __init__(self, db: Session) -> None: ...

    def list(self) -> list[CategoryRule]:
        """Returns CategoryRule ORM objects ordered by priority.
           .id (UUID), .pattern (str), .category_id (UUID), .priority (int)
           NOTE: No relationship to Category — must look up category name separately.
        """

    def delete(self, rule_id: UUID) -> None:
        """Soft-deletes a rule. Raises ValueError if not found."""
```

From backend/app/services/import_service.py:
```python
class ImportService:
    def __init__(self, db: Session) -> None: ...

    def import_pdf(
        self, account_id: UUID | None, filename: str, pdf_bytes: bytes
    ) -> ImportResult:
        """Import a PDF. account_id=None triggers auto-detect from PDF content.
           Returns ImportResult pydantic:
             .added (int), .skipped (int), .reconciled (bool),
             .discrepancy_cents (int), .batch_id (UUID)
           May raise: DuplicateFileError, ScannedPDFError, UnsupportedBankError
        """
```

From backend/app/services/account_service.py:
```python
class AccountService:
    def __init__(self, db: Session) -> None: ...

    def list_with_balances(self) -> list[dict]:
        """Returns dicts with keys: id, name, type, institution,
           balance_cents (int|None), last_import_date (date|None)
        """
```

From backend/app/models/category.py:
```python
class Category(Base, TimestampMixin, SoftDeleteMixin):
    id: Mapped[uuid_pk]
    name: Mapped[str]  # String(255), unique
```

IMPORTANT: CategoryRule has no ORM relationship to Category. Transaction has no ORM
relationship to Category. To display category names, you must query the Category model
separately:
```python
from sqlalchemy import select
from backend.app.models.category import Category
categories = {c.id: c.name for c in db.scalars(select(Category)).all()}
```
</interfaces>
</context>

<tasks>

<task type="auto">
  <name>Task 1: Wire up Transactions, Budget, Reports, and Rules screens</name>
  <files>tui/screens/transactions.py, tui/screens/budget.py, tui/screens/reports.py, tui/screens/rules.py</files>
  <action>
Wire up all 4 screens following the same pattern established in `tui/screens/accounts.py`:
- `db = SessionLocal()` in `on_mount()`, wrapped in `try/finally` with `db.close()`
- Service calls using the exact signatures documented in the interfaces block above

**transactions.py — TransactionsScreen:**
1. In `on_mount()`, create `TransactionService(db)` and call `.list(limit=50)`.
2. For each Transaction ORM object returned, add a row:
   - Date: `str(txn.date)` (already a date object)
   - Description: `txn.description` (truncate to 60 chars for readability)
   - Amount: format `txn.amount_cents` as `R X,XXX.XX` using `f"R{txn.amount_cents / 100:,.2f}"`
   - Type: `txn.type.value` (the string "DEBIT" or "CREDIT")
   - Category: Look up `txn.category_id` in a category name dict. Build the dict first:
     ```python
     from sqlalchemy import select
     from backend.app.models.category import Category
     cats = {c.id: c.name for c in db.scalars(select(Category)).all()}
     ```
     Then `cats.get(txn.category_id, "—")` for display.
3. Wrap the data-loading block in `try/except Exception: pass` and `finally: db.close()`.

**budget.py — BudgetScreen:**
1. Change columns to: "Category", "Budget (R)", "Spent (R)", "Remaining (R)".
   Remove the "Month" column — we're showing one month at a time.
2. In `on_mount()`, create `ReportingService(db)` and call `.get_budget_vs_actual(date.today())`.
   This already anchors to 1st of current month internally.
3. For each `BudgetVsActual` result:
   - Category: `item.category_name`
   - Budget: `f"R{item.budget_cents / 100:,.2f}"`
   - Spent: `f"R{item.actual_cents / 100:,.2f}"`
   - Remaining: `f"R{item.variance_cents / 100:,.2f}"`
4. Use Textual's `Rich` markup in the cell for remaining — use `Text` from `rich.text`:
   ```python
   from rich.text import Text
   remaining_cents = item.variance_cents
   remaining_str = f"R{remaining_cents / 100:,.2f}"
   style = "green" if remaining_cents >= 0 else "red"
   remaining_cell = Text(remaining_str, style=style)
   ```
   Then pass `remaining_cell` as the column value in `add_row()`. Textual's DataTable
   renders Rich Text objects natively.
5. Add a `Static` header above the table showing "Budget: {month_name} {year}" using
   `date.today().strftime("%B %Y")`.

**reports.py — ReportsScreen:**
1. Columns: "Month", "Income (R)", "Expenses (R)", "Net (R)".
2. In `on_mount()`, create `ReportingService(db)` and call `.get_cash_flow_history(months=6)`.
3. For each `IncomeVsExpenses` result (already in chronological order):
   - Month: `item.month.strftime("%b %Y")` (e.g. "Apr 2026")
   - Income: `f"R{item.income_cents / 100:,.2f}"`
   - Expenses: `f"R{item.expenses_cents / 100:,.2f}"`
   - Net: `f"R{item.net_savings_cents / 100:,.2f}"` — colour green if >= 0, red if < 0
     (same Rich Text approach as budget screen)

**rules.py — RulesScreen:**
1. Columns stay: "Pattern", "Category", "Priority".
2. In `on_mount()`, create `CategoryRuleService(db)` and call `.list()`.
3. Build category name dict same as transactions screen.
4. For each `CategoryRule`:
   - Pattern: `rule.pattern`
   - Category: `cats.get(rule.category_id, "—")`
   - Priority: `str(rule.priority)`
5. Store each rule's `id` in the row by passing `key=str(rule.id)` to `table.add_row()`.
6. Add a `cursor_type = "row"` on the DataTable so rows are selectable.
7. Add a Textual `Binding` for "d" key (delete selected rule):
   ```python
   from textual.binding import Binding
   # On the class:
   BINDINGS = [Binding("d", "delete_rule", "Delete Rule")]
   ```
8. Implement `action_delete_rule()`:
   - Get selected row key from `table.cursor_row` and `table.get_row_at()`.
   - The row key is the rule UUID string set via `key=` in step 5.
   - Open a new `SessionLocal()`, create `CategoryRuleService(db)`, call `.delete(UUID(row_key))`.
   - After delete, call `table.remove_row(row_key)` to remove from the UI.
   - Wrap in try/except, close db in finally.

All imports must use `backend.app.` prefix (matching the existing pattern in accounts.py).
  </action>
  <verify>
    <automated>cd /home/slade/Documents/shared/Personal/Life/Budget && PYTHONPATH=. uv run python -c "
from tui.screens.transactions import TransactionsScreen
from tui.screens.budget import BudgetScreen
from tui.screens.reports import ReportsScreen
from tui.screens.rules import RulesScreen
print('All screens import OK')
"</automated>
  </verify>
  <done>
  - TransactionsScreen loads 50 most recent transactions showing Date, Description, Amount (R X,XXX.XX), Type, Category name
  - BudgetScreen loads current month budget vs actual with green/red remaining column
  - ReportsScreen loads last 6 months income/expense/net summary
  - RulesScreen loads all rules with "d" keybinding to delete selected rule
  </done>
</task>

<task type="auto">
  <name>Task 2: Add PDF import flow to AccountsScreen</name>
  <files>tui/screens/accounts.py</files>
  <action>
Add a PDF import widget below the accounts DataTable in AccountsScreen.

1. In `compose()`, after `yield DataTable()`, add:
   ```python
   from textual.widgets import Input, Label
   yield Input(placeholder="Enter PDF file path to import...", id="pdf-path")
   yield Label("", id="import-status")
   ```

2. Handle the Input submission. Add an `on_input_submitted` method:
   ```python
   def on_input_submitted(self, event: Input.Submitted) -> None:
       if event.input.id != "pdf-path":
           return
       pdf_path = event.value.strip()
       if not pdf_path:
           return
       status = self.query_one("#import-status", Label)
       ...
   ```

3. In the handler:
   a. Read the PDF file from disk:
      ```python
      import os
      if not os.path.isfile(pdf_path):
          status.update(f"File not found: {pdf_path}")
          return
      with open(pdf_path, "rb") as f:
          pdf_bytes = f.read()
      filename = os.path.basename(pdf_path)
      ```
   b. Call `ImportService(db).import_pdf(account_id=None, filename=filename, pdf_bytes=pdf_bytes)`.
      Pass `account_id=None` to trigger auto-detection from the PDF content.
   c. On success, update the label:
      `status.update(f"Imported: {result.added} added, {result.skipped} skipped, reconciled={result.reconciled}")`
   d. Catch specific exceptions from the adapters module:
      ```python
      from backend.app.adapters import DuplicateFileError, ScannedPDFError, UnsupportedBankError
      ```
      - `DuplicateFileError` -> `status.update(f"Duplicate: {e}")`
      - `ScannedPDFError` -> `status.update(f"Scanned PDF not supported: {e}")`
      - `UnsupportedBankError` -> `status.update(f"Unsupported bank: {e}")`
      - Generic `Exception` -> `status.update(f"Error: {e}")`
   e. Wrap DB usage in try/finally with db.close().

4. After a successful import, refresh the accounts table by calling a `_load_accounts()` method.
   Refactor: extract the existing `on_mount()` table-loading logic into `_load_accounts()`.
   In `_load_accounts()`:
   - Clear all rows: `table.clear()`
   - Re-add columns only if table has no columns yet (check `table.columns`)
   - Re-fetch accounts from `AccountService(db).list_with_balances()`
   - Call `_load_accounts()` from both `on_mount()` and after successful import.

5. Clear the input after submission: `event.input.value = ""`
  </action>
  <verify>
    <automated>cd /home/slade/Documents/shared/Personal/Life/Budget && PYTHONPATH=. uv run python -c "
from tui.screens.accounts import AccountsScreen
a = AccountsScreen()
# Verify the class has on_input_submitted method
assert hasattr(a, 'on_input_submitted'), 'Missing input handler'
print('AccountsScreen import flow wired OK')
"</automated>
  </verify>
  <done>
  - AccountsScreen has an Input widget for PDF file path below the accounts table
  - Submitting a valid PDF path calls ImportService.import_pdf(account_id=None, ...) for auto-detection
  - Result shown inline: "Imported: N added, M skipped, reconciled=True/False"
  - Error cases handled: file not found, duplicate, scanned PDF, unsupported bank
  - Accounts table refreshes after successful import
  </done>
</task>

</tasks>

<verification>
Run the full TUI to verify all screens load without errors:
```bash
cd /home/slade/Documents/shared/Personal/Life/Budget && PYTHONPATH=. uv run python -m tui.main
```
- Tab through all 5 tabs — each should display column headers and any data from the DB
- On Rules tab, pressing "d" with a selected row should remove it
- On Accounts tab, typing a path and pressing Enter should show an import result or error
</verification>

<success_criteria>
- All 5 TUI screens load real data from the SQLite database via direct service calls
- Financial amounts display as R X,XXX.XX
- Budget "Remaining" column is green (positive) or red (negative)
- Reports "Net" column is green (positive) or red (negative)
- Rules screen supports "d" to delete selected rule
- PDF import on Accounts screen reads file, calls ImportService, shows result, refreshes table
- No HTTP calls — all communication is direct Python service layer calls
- All DB sessions properly closed in finally blocks
</success_criteria>
