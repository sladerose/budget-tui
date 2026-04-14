# Dashboard Layout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `DashboardScreen` that launches by default when `run-tui.sh` is run — replacing the `TabbedContent` tabs view with a single btop-style panel layout showing KPIs, accounts, spending, budget, and cash flow.

**Architecture:** Replace `TabbedContent` in `BudgetApp.compose()` with a `ContentSwitcher`. `DashboardScreen` is the initial pane. All existing screens remain as `ContentSwitcher` panes, switched via keybindings. `DashboardScreen` composes three `Horizontal` rows: KPI hero (4 panels), mid row (accounts + spending chart), bottom row (budget bars + cash flow chart).

**Tech Stack:** Textual (Python), textual-plotext (braille charts), Rich markup (budget bars), existing `ReportingService` + `AccountService` via direct `SessionLocal`.

---

## File Map

| Action | Path | Purpose |
|--------|------|---------|
| Create | `tui/screens/dashboard.py` | `DashboardScreen` widget — all dashboard panel logic |
| Modify | `tui/utils/theme.py` | Add dashboard panel CSS rules to `generate_tcss()` |
| Modify | `tui/main.py` | Swap `TabbedContent` → `ContentSwitcher`, add keybindings |

---

### Task 1: Dashboard CSS in `theme.py`

**Files:**
- Modify: `tui/utils/theme.py`

The `generate_tcss()` function returns a CSS string. Add rules for the dashboard layout containers and KPI panels. Append this block inside the `return f"""..."""` string, before the closing `"""`.

- [ ] **Step 1: Open `tui/utils/theme.py` and append CSS to `generate_tcss()`**

Find the closing `"""` of the return string (line ~301) and insert before it:

```python
# Dashboard layout
"""
#dashboard {{
    layout: vertical;
    height: 1fr;
}}

#kpi-row {{
    height: 5;
    layout: horizontal;
}}

#kpi-nw {{
    width: 2fr;
    border: round {c2};
    border-title-color: {c2};
    border-title-style: bold;
    padding: 0 1;
    background: {bg};
}}

#kpi-income {{
    width: 1fr;
    border: round {c6};
    border-title-color: {c6};
    border-title-style: bold;
    padding: 0 1;
    background: {bg};
}}

#kpi-expense {{
    width: 1fr;
    border: round {c1};
    border-title-color: {c1};
    border-title-style: bold;
    padding: 0 1;
    background: {bg};
}}

#kpi-savings {{
    width: 1fr;
    border: round {c3};
    border-title-color: {c3};
    border-title-style: bold;
    padding: 0 1;
    background: {bg};
}}

#mid-row {{
    height: 1fr;
    layout: horizontal;
}}

#bot-row {{
    height: 1fr;
    layout: horizontal;
}}

#accounts-panel {{
    width: 1fr;
    border: round {c6};
    border-title-color: {c6};
    border-title-style: bold;
    padding: 0 1;
    background: {bg};
}}

#spending-panel {{
    width: 1fr;
    border: round {accent};
    border-title-color: {accent};
    border-title-style: bold;
    padding: 0 0;
    background: {bg};
}}

#spending-chart {{
    height: 1fr;
    background: {bg};
}}

#budget-panel {{
    width: 1fr;
    border: round {c2};
    border-title-color: {c2};
    border-title-style: bold;
    padding: 0 1;
    background: {bg};
}}

#cashflow-panel {{
    width: 1fr;
    border: round {c5};
    border-title-color: {c5};
    border-title-style: bold;
    padding: 0 0;
    background: {bg};
}}

#cashflow-dashboard-chart {{
    height: 1fr;
    background: {bg};
}}
"""
```

Note: In the f-string context `c6 = colors["color6"]` and `c5 = colors["color5"]` — add these variable assignments at the top of `generate_tcss()` alongside the existing `c0`–`c8` assignments:

```python
c5 = colors["color5"]   # purple
c6 = colors["color6"]   # teal
```

- [ ] **Step 2: Verify the TUI still launches without errors**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget
python -m tui
```

Expected: app opens, existing tabs work, no CSS parse errors.

- [ ] **Step 3: Commit**

```bash
git add tui/utils/theme.py
git commit -m "feat(dashboard): add dashboard panel CSS to theme generator"
```

---

### Task 2: `DashboardScreen` skeleton

**Files:**
- Create: `tui/screens/dashboard.py`

Build the compose layout first — empty panels with correct IDs. Verify structure before wiring data.

- [ ] **Step 1: Create `tui/screens/dashboard.py`**

```python
"""Dashboard screen -- single-pane btop-style overview."""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Static
from textual_plotext import PlotextPlot


class DashboardScreen(Static):
    """Single-pane dashboard: KPI hero + accounts/spending + budget/cashflow."""

    def compose(self) -> ComposeResult:
        with Vertical(id="dashboard"):
            with Horizontal(id="kpi-row"):
                yield Static("", id="kpi-nw")
                yield Static("", id="kpi-income")
                yield Static("", id="kpi-expense")
                yield Static("", id="kpi-savings")
            with Horizontal(id="mid-row"):
                yield Static("", id="accounts-panel")
                with Vertical(id="spending-panel"):
                    yield PlotextPlot(id="spending-chart")
            with Horizontal(id="bot-row"):
                yield Static("", id="budget-panel")
                with Vertical(id="cashflow-panel"):
                    yield PlotextPlot(id="cashflow-dashboard-chart")
```

- [ ] **Step 2: Wire `DashboardScreen` into `main.py` temporarily to verify layout**

In `tui/main.py`, add the import and yield the dashboard as first pane (leave `TabbedContent` untouched for now):

```python
from tui.screens.dashboard import DashboardScreen
```

Then inside `compose()`, add before the `with TabbedContent():` line:

```python
yield DashboardScreen(id="dashboard-preview")
```

Run the TUI — confirm no import/layout errors. Then remove this temporary line before the next task.

- [ ] **Step 3: Commit**

```bash
git add tui/screens/dashboard.py tui/main.py
git commit -m "feat(dashboard): add DashboardScreen skeleton with panel layout"
```

---

### Task 3: KPI hero panels — net worth, income, expenses, savings

**Files:**
- Modify: `tui/screens/dashboard.py`

Load data on `on_mount` and populate the four KPI panels. Use Rich markup for color.

- [ ] **Step 1: Add imports and `on_mount` data load to `DashboardScreen`**

Replace the entire file content:

```python
"""Dashboard screen -- single-pane btop-style overview."""

from datetime import date
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Static
from textual_plotext import PlotextPlot

from app.db.session import SessionLocal
from app.services.account_service import AccountService
from app.services.reporting_service import ReportingService
from tui.utils.theme import get_omarchy_colors


def _fmt_rands(cents: int) -> str:
    """Format integer cents as 'R X,XXX,XXX' string."""
    rands = abs(cents) / 100
    prefix = "-R" if cents < 0 else "R"
    return f"{prefix} {rands:,.0f}"


class DashboardScreen(Static):
    """Single-pane dashboard: KPI hero + accounts/spending + budget/cashflow."""

    def __init__(self, month: date | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        self._month = month or date.today().replace(day=1)
        self._colors = get_omarchy_colors()

    def compose(self) -> ComposeResult:
        with Vertical(id="dashboard"):
            with Horizontal(id="kpi-row"):
                yield Static("", id="kpi-nw")
                yield Static("", id="kpi-income")
                yield Static("", id="kpi-expense")
                yield Static("", id="kpi-savings")
            with Horizontal(id="mid-row"):
                yield Static("", id="accounts-panel")
                with Vertical(id="spending-panel"):
                    yield PlotextPlot(id="spending-chart")
            with Horizontal(id="bot-row"):
                yield Static("", id="budget-panel")
                with Vertical(id="cashflow-panel"):
                    yield PlotextPlot(id="cashflow-dashboard-chart")

    def on_mount(self) -> None:
        self._load_kpis()

    def _load_kpis(self) -> None:
        c = self._colors
        c2, c6, c1, c3 = c["color2"], c["color6"], c["color1"], c["color3"]

        db = SessionLocal()
        try:
            svc = ReportingService(db)

            # Net worth: take the latest point from a 1-month history window
            nw_history = svc.get_net_worth_history(months=1)
            nw_cents = nw_history[0].net_worth_cents if nw_history else 0
            assets_cents = nw_history[0].assets_cents if nw_history else 0
            liabilities_cents = nw_history[0].liabilities_cents if nw_history else 0

            ive = svc.get_income_vs_expenses(self._month)
            income_cents = ive.income_cents
            expenses_cents = ive.expenses_cents
            savings_cents = ive.net_savings_cents
        finally:
            db.close()

        nw_panel = self.query_one("#kpi-nw", Static)
        nw_panel.update(
            f"[bold {c2}]{_fmt_rands(nw_cents)}[/]\n"
            f"[dim]assets {_fmt_rands(assets_cents)} · liabilities {_fmt_rands(liabilities_cents)}[/]"
        )
        nw_panel.border_title = "NET WORTH"

        inc_panel = self.query_one("#kpi-income", Static)
        inc_panel.update(f"[bold {c6}]{_fmt_rands(income_cents)}[/]")
        inc_panel.border_title = "INCOME"

        exp_panel = self.query_one("#kpi-expense", Static)
        exp_panel.update(f"[bold {c1}]{_fmt_rands(expenses_cents)}[/]")
        exp_panel.border_title = "EXPENSES"

        savings_color = c1 if savings_cents < 0 else c3
        pct = (savings_cents / income_cents * 100) if income_cents else 0
        sav_panel = self.query_one("#kpi-savings", Static)
        sav_panel.update(
            f"[bold {savings_color}]{_fmt_rands(savings_cents)}[/]\n"
            f"[dim]{pct:.1f}% of income[/]"
        )
        sav_panel.border_title = "SAVINGS"
```

- [ ] **Step 2: Run TUI and verify KPI panels show data**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget
python -m tui
```

Expected: four bordered panels with NET WORTH / INCOME / EXPENSES / SAVINGS titles and values.

- [ ] **Step 3: Commit**

```bash
git add tui/screens/dashboard.py
git commit -m "feat(dashboard): load and display KPI hero panels"
```

---

### Task 4: Accounts panel

**Files:**
- Modify: `tui/screens/dashboard.py`

Add `_load_accounts()` method. Call it from `on_mount`. Groups accounts by type with dim group labels.

- [ ] **Step 1: Add `_load_accounts()` and call it from `on_mount`**

Add after `_load_kpis()` in `DashboardScreen`:

```python
    def _load_accounts(self) -> None:
        c = self._colors
        c2, c1, c0 = c["color2"], c["color1"], c["color0"]

        db = SessionLocal()
        try:
            accts = AccountService(db).list_with_balances()
        finally:
            db.close()

        groups = [
            ("transaction", "CHEQUE"),
            ("savings", "SAVINGS"),
            ("loans", "LOAN"),
        ]

        lines: list[str] = []
        for group_label, acct_type in groups:
            members = [a for a in accts if a.get("type") == acct_type]
            if not members:
                continue
            lines.append(f"[dim {c0}]{group_label}[/]")
            for a in members:
                bal = a.get("balance_cents")
                if bal is None:
                    bal_str = "[dim]—[/]"
                elif bal < 0:
                    bal_str = f"[{c1}]{_fmt_rands(bal)}[/]"
                else:
                    bal_str = f"[{c2}]{_fmt_rands(bal)}[/]"
                inst = a.get("institution", "")
                name = a.get("name", "")
                lines.append(f" {name} [{c0}]{inst}[/]  {bal_str}")

        panel = self.query_one("#accounts-panel", Static)
        panel.update("\n".join(lines))
        panel.border_title = "ACCOUNTS"
```

Update `on_mount` to call both loaders:

```python
    def on_mount(self) -> None:
        self._load_kpis()
        self._load_accounts()
```

- [ ] **Step 2: Run and verify accounts panel**

```bash
python -m tui
```

Expected: ACCOUNTS panel shows grouped rows with coloured balances.

- [ ] **Step 3: Commit**

```bash
git add tui/screens/dashboard.py
git commit -m "feat(dashboard): populate accounts panel with grouped balances"
```

---

### Task 5: Spending panel (horizontal bar chart)

**Files:**
- Modify: `tui/screens/dashboard.py`

Reuse `apply_omarchy_theme` + `PlotextPlot` pattern from `ReportsScreen`. Top 8 categories by spend for the selected month.

- [ ] **Step 1: Add `charts` import and `_load_spending()` method**

Add to imports at top of `dashboard.py`:

```python
from tui.utils.charts import apply_omarchy_theme, cents_to_rands
```

Add method to `DashboardScreen`:

```python
    def _load_spending(self) -> None:
        db = SessionLocal()
        try:
            svc = ReportingService(db)
            budget_data = svc.get_budget_vs_actual(self._month)
        finally:
            db.close()

        chart = self.query_one("#spending-chart", PlotextPlot)
        chart.plt.clear_figure()
        colors = apply_omarchy_theme(chart.plt)

        top = [b for b in budget_data if b.actual_cents > 0][:8]
        if not top:
            chart.plt.text("No spending data", x=0.5, y=0.5)
        else:
            labels = [b.category_name[:14] for b in top]
            values = [cents_to_rands(b.actual_cents) for b in top]
            chart.plt.bar(
                labels,
                values,
                color=colors["accent"],
                orientation="horizontal",
            )
            chart.plt.title("SPENDING")
        chart.refresh()

        panel = self.query_one("#spending-panel", Vertical)
        panel.border_title = "SPENDING"
```

Update `on_mount`:

```python
    def on_mount(self) -> None:
        self._load_kpis()
        self._load_accounts()
        self._load_spending()
```

- [ ] **Step 2: Run and verify spending panel**

```bash
python -m tui
```

Expected: SPENDING panel shows horizontal bar chart with category names and Rand values.

- [ ] **Step 3: Commit**

```bash
git add tui/screens/dashboard.py
git commit -m "feat(dashboard): add spending horizontal bar chart panel"
```

---

### Task 6: Budget panel (progress bars)

**Files:**
- Modify: `tui/screens/dashboard.py`

Build budget progress bars using Rich markup block characters. Green < 80%, yellow 80–99%, red ≥ 100%.

- [ ] **Step 1: Add `_budget_bar()` helper and `_load_budget()` method**

Add `_budget_bar` as a module-level function (no `self` needed):

```python
def _budget_bar(actual: int, budget: int, width: int = 20) -> str:
    """Render a Rich markup progress bar string.

    Returns a string like '████████░░░░  80%' coloured by fill ratio.
    """
    if budget <= 0:
        return "[dim]no budget set[/]"
    ratio = actual / budget
    filled = min(int(ratio * width), width)
    bar = "█" * filled + "░" * (width - filled)
    pct = ratio * 100
    if ratio >= 1.0:
        color = "color1"   # red — over budget
        flag = " !"
    elif ratio >= 0.8:
        color = "color3"   # yellow — approaching
        flag = ""
    else:
        color = "color2"   # green — ok
        flag = ""
    return f"[{color}]{bar}[/] [{color}]{pct:.0f}%{flag}[/]"
```

Add method to `DashboardScreen`:

```python
    def _load_budget(self) -> None:
        c = self._colors
        c0 = c["color0"]

        db = SessionLocal()
        try:
            svc = ReportingService(db)
            rows = svc.get_budget_vs_actual(self._month)
        finally:
            db.close()

        # Only show categories that have a budget set
        budgeted = [r for r in rows if r.budget_cents > 0]
        lines: list[str] = []
        for r in budgeted:
            name = r.category_name[:16]
            bar = _budget_bar(r.actual_cents, r.budget_cents)
            amt = f"[{c0}]{_fmt_rands(r.actual_cents)}/{_fmt_rands(r.budget_cents)}[/]"
            lines.append(f"{name:<16} {bar}  {amt}")

        panel = self.query_one("#budget-panel", Static)
        panel.update("\n".join(lines) if lines else "[dim]No budgets set[/]")
        panel.border_title = "BUDGET"
```

Update `on_mount`:

```python
    def on_mount(self) -> None:
        self._load_kpis()
        self._load_accounts()
        self._load_spending()
        self._load_budget()
```

- [ ] **Step 2: Write unit tests for `_budget_bar`**

Create `backend/tests/test_dashboard_helpers.py`:

```python
"""Unit tests for DashboardScreen helper functions."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

from tui.screens.dashboard import _budget_bar, _fmt_rands


def test_fmt_rands_positive():
    assert _fmt_rands(150000) == "R 1,500"


def test_fmt_rands_negative():
    assert _fmt_rands(-89000000) == "-R 890,000"


def test_fmt_rands_zero():
    assert _fmt_rands(0) == "R 0"


def test_budget_bar_ok():
    result = _budget_bar(4000, 10000)  # 40% — green
    assert "color2" in result
    assert "40%" in result
    assert "!" not in result


def test_budget_bar_warning():
    result = _budget_bar(8500, 10000)  # 85% — yellow
    assert "color3" in result
    assert "85%" in result


def test_budget_bar_over():
    result = _budget_bar(12000, 10000)  # 120% — red
    assert "color1" in result
    assert "!" in result


def test_budget_bar_no_budget():
    result = _budget_bar(5000, 0)
    assert "no budget set" in result


def test_budget_bar_exactly_100():
    result = _budget_bar(10000, 10000)
    assert "color1" in result
    assert "!" in result
```

- [ ] **Step 3: Run tests to verify they pass**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget/backend
python -m pytest tests/test_dashboard_helpers.py -v
```

Expected: all 8 tests PASS.

- [ ] **Step 4: Run TUI and verify budget panel**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget
python -m tui
```

Expected: BUDGET panel shows colour-coded progress bars for all budgeted categories.

- [ ] **Step 5: Commit**

```bash
git add tui/screens/dashboard.py backend/tests/test_dashboard_helpers.py
git commit -m "feat(dashboard): add budget progress bars panel with tests"
```

---

### Task 7: Cash flow panel (braille line chart)

**Files:**
- Modify: `tui/screens/dashboard.py`

Reuse the exact pattern from `ReportsScreen._load_cashflow()`. Income line green, expenses line red.

- [ ] **Step 1: Add `_load_cashflow()` method**

```python
    def _load_cashflow(self) -> None:
        db = SessionLocal()
        try:
            svc = ReportingService(db)
            results = svc.get_cash_flow_history(months=6)
        finally:
            db.close()

        chart = self.query_one("#cashflow-dashboard-chart", PlotextPlot)
        chart.plt.clear_figure()
        colors = apply_omarchy_theme(chart.plt)

        if not results:
            chart.plt.text("No cash flow data", x=0.5, y=0.5)
        else:
            x_labels = [item.month.strftime("%b") for item in results]
            income_y = [cents_to_rands(item.income_cents) for item in results]
            expenses_y = [cents_to_rands(item.expenses_cents) for item in results]
            chart.plt.plot(income_y, label="Income", color=colors["color2"], marker="braille")
            chart.plt.plot(expenses_y, label="Expenses", color=colors["color1"], marker="braille")
            ticks = list(range(1, len(x_labels) + 1))
            chart.plt.xticks(ticks, x_labels)
            chart.plt.title("CASH FLOW · 6M")

        chart.refresh()

        panel = self.query_one("#cashflow-panel", Vertical)
        panel.border_title = "CASH FLOW"
```

Update `on_mount`:

```python
    def on_mount(self) -> None:
        self._load_kpis()
        self._load_accounts()
        self._load_spending()
        self._load_budget()
        self._load_cashflow()
```

- [ ] **Step 2: Run TUI and verify cash flow panel**

```bash
python -m tui
```

Expected: CASH FLOW panel shows braille line chart with income/expenses over 6 months.

- [ ] **Step 3: Commit**

```bash
git add tui/screens/dashboard.py
git commit -m "feat(dashboard): add cash flow braille chart panel"
```

---

### Task 8: Month navigation (`[` / `]` keys)

**Files:**
- Modify: `tui/screens/dashboard.py`

Add keybindings to step the month forward/backward. All `_load_*` methods use `self._month` so they reload correctly.

- [ ] **Step 1: Add `BINDINGS` and month action methods**

Add to `DashboardScreen` class body (after the class docstring):

```python
    BINDINGS = [
        ("[", "prev_month", "Prev month"),
        ("]", "next_month", "Next month"),
    ]
```

Add methods:

```python
    def action_prev_month(self) -> None:
        """Step back one month."""
        m = self._month
        if m.month == 1:
            self._month = m.replace(year=m.year - 1, month=12)
        else:
            self._month = m.replace(month=m.month - 1)
        self._reload_all()

    def action_next_month(self) -> None:
        """Step forward one month."""
        m = self._month
        if m.month == 12:
            self._month = m.replace(year=m.year + 1, month=1)
        else:
            self._month = m.replace(month=m.month + 1)
        self._reload_all()

    def _reload_all(self) -> None:
        """Reload all panels for the current month."""
        self._load_kpis()
        self._load_accounts()
        self._load_spending()
        self._load_budget()
        self._load_cashflow()
```

- [ ] **Step 2: Write unit tests for month navigation logic**

Add to `backend/tests/test_dashboard_helpers.py`:

```python
from datetime import date


def _prev_month(m: date) -> date:
    if m.month == 1:
        return m.replace(year=m.year - 1, month=12)
    return m.replace(month=m.month - 1)


def _next_month(m: date) -> date:
    if m.month == 12:
        return m.replace(year=m.year + 1, month=1)
    return m.replace(month=m.month + 1)


def test_prev_month_normal():
    assert _prev_month(date(2026, 4, 1)) == date(2026, 3, 1)


def test_prev_month_jan_wraps():
    assert _prev_month(date(2026, 1, 1)) == date(2025, 12, 1)


def test_next_month_normal():
    assert _next_month(date(2026, 4, 1)) == date(2026, 5, 1)


def test_next_month_dec_wraps():
    assert _next_month(date(2026, 12, 1)) == date(2027, 1, 1)
```

- [ ] **Step 3: Run tests**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget/backend
python -m pytest tests/test_dashboard_helpers.py -v
```

Expected: all 12 tests PASS.

- [ ] **Step 4: Run TUI and test month navigation**

```bash
python -m tui
```

Press `[` and `]` — verify KPIs + budget + spending panels update to reflect the selected month.

- [ ] **Step 5: Commit**

```bash
git add tui/screens/dashboard.py backend/tests/test_dashboard_helpers.py
git commit -m "feat(dashboard): add month navigation with [ ] keybindings"
```

---

### Task 9: Wire into `main.py` — replace `TabbedContent` with `ContentSwitcher`

**Files:**
- Modify: `tui/main.py`

Replace `TabbedContent` + `TabPane` layout with `ContentSwitcher`. Dashboard is `initial`. All existing screen widgets become direct children.

- [ ] **Step 1: Rewrite `tui/main.py`**

```python
"""Household Budget TUI -- main application entry point."""

from textual.app import App, ComposeResult
from textual.widgets import ContentSwitcher, Footer, Label

from tui.screens.accounts import AccountsScreen
from tui.screens.budget import BudgetScreen
from tui.screens.dashboard import DashboardScreen
from tui.screens.reports import ReportsScreen
from tui.screens.rules import RulesScreen
from tui.screens.transactions import TransactionsScreen
from tui.utils.theme import generate_tcss, get_omarchy_colors


class BudgetApp(App):
    """Household Budget TUI application."""

    TITLE = "Household Budget"
    CSS = generate_tcss(get_omarchy_colors())
    BINDINGS = [
        ("d", "show_pane('dashboard')", "Dashboard"),
        ("a", "show_pane('accounts')", "Accounts"),
        ("t", "show_pane('transactions')", "Transactions"),
        ("b", "show_pane('budget')", "Budget"),
        ("R", "show_pane('reports')", "Reports"),
        ("r", "show_pane('rules')", "Rules"),
        ("i", "import_all", "Import"),
        ("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Label("▐ BUDGET", id="app-title")
        with ContentSwitcher(initial="dashboard"):
            yield DashboardScreen(id="dashboard")
            yield AccountsScreen(id="accounts")
            yield TransactionsScreen(id="transactions")
            yield BudgetScreen(id="budget")
            yield ReportsScreen(id="reports")
            yield RulesScreen(id="rules")
        yield Footer()

    def action_show_pane(self, pane_id: str) -> None:
        self.query_one(ContentSwitcher).current = pane_id

    def action_import_all(self) -> None:
        """Switch to Accounts pane and trigger scan import."""
        self.query_one(ContentSwitcher).current = "accounts"
        self.query_one(AccountsScreen).action_scan_import()


if __name__ == "__main__":
    app = BudgetApp()
    app.run()
```

- [ ] **Step 2: Run TUI and verify**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget
python -m tui
```

Expected:
- Opens directly to dashboard — no tab bar visible
- `d` → dashboard, `a` → accounts, `t` → transactions, `b` → budget, `R` → reports, `r` → rules
- `i` → switches to accounts and triggers import
- `q` → quits
- Footer shows all keybindings

- [ ] **Step 3: Run full test suite to check nothing is broken**

```bash
cd /home/slade/Documents/shared/Personal/Life/Budget/backend
python -m pytest tests/ -v
```

Expected: all existing tests still PASS.

- [ ] **Step 4: Commit**

```bash
git add tui/main.py
git commit -m "feat(dashboard): replace TabbedContent with ContentSwitcher, dashboard as default view"
```
