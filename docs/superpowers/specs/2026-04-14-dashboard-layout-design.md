# Dashboard Layout Design

**Date:** 2026-04-14  
**Status:** Approved

## Goal

Replace the `TabbedContent` launch view with a single-screen TUI dashboard. When the user runs `run-tui.sh`, they land directly on the dashboard — no tab bar visible. All other screens remain accessible via keybindings.

## Layout

Four panel rows filling the terminal:

```
┌─ BUDGET ───────────────────────── April 2026 [◄ ►] ─┐
│ ╭─ NET WORTH ────╮ ╭─ INCOME ──╮ ╭─ EXPENSES ╮ ╭─ SAVINGS ─╮ │
│ │  R 1,240,000   │ │ R 32,500  │ │ R 24,100  │ │  R 8,400  │ │
│ ╰────────────────╯ ╰───────────╯ ╰───────────╯ ╰───────────╯ │
│ ╭─ ACCOUNTS ─────────────╮ ╭─ SPENDING · MONTH ─────────────╮ │
│ │ transaction             │ │ Groceries ████░░  R 4,500      │ │
│ │  FNB Cheque   R 12,400  │ │ Utilities ███░░░  R 2,700      │ │
│ │ savings                 │ │ Dining    ██░░░░  R 1,800      │ │
│ │  Money Market R 48,200  │ │ ...                            │ │
│ │ loans                   │ ╰────────────────────────────────╯ │
│ │  Home Loan  -R 890,000  │                                    │
│ ╰─────────────────────────╯                                    │
│ ╭─ BUDGET · MONTH ────────╮ ╭─ CASH FLOW · 6 MONTHS ─────────╮ │
│ │ Groceries ████████░  90%│ │ [braille line chart]           │ │
│ │ Dining    ██████████ !  │ │ income / expenses              │ │
│ │ Fuel      ██████░░░  60%│ ╰────────────────────────────────╯ │
│ ╰─────────────────────────╯                                    │
│ [d] Dashboard [a] Accounts [t] Transactions [b] Budget [R] Reports [r] Rules [i] Import [q] Quit │
└──────────────────────────────────────────────────────────────┘
```

### Row 1 — KPI Hero

Four panels in `Horizontal`:
- **NET WORTH** (2fr wide): net worth in cents → `R X,XXX,XXX`. Subtitle: `assets RX.XXM · liabilities RXXXK`. Color: `color2` (green).
- **INCOME** (1fr): `incomeVsExpenses.income_cents`. Color: `color6` (teal).
- **EXPENSES** (1fr): `incomeVsExpenses.expenses_cents`. Color: `color1` (red).
- **SAVINGS** (1fr): net savings cents. Subtitle: `X.X% of income`. Color: `color3` (yellow). Turns `color1` (red) if negative.

Month context from a `[◄ month ►]` control docked in the title bar. Default: current month. All panels below respect the selected month.

### Row 2 — Accounts + Spending

Two panels side by side (1fr each):

**ACCOUNTS panel:**
- Grouped by type: `transaction / savings / loans`
- Each row: `name  institution  balance`
- Positive balances in `color2`, negative in `color1`
- No buttons — read-only summary

**SPENDING panel:**
- Horizontal bar chart via `PlotextPlot`
- Top 8 categories by spend for the selected month
- Bars colored with omarchy accent palette

### Row 3 — Budget + Cash Flow

Two panels side by side (1fr each):

**BUDGET panel:**
- One row per category that has a budget set
- Progress bar: `█` characters filled to `actual/budget` ratio
- Colors: green < 80%, yellow 80–99%, red ≥ 100%
- Shows `actual / budget · pct%` on each row
- Over-budget rows append `!`

**CASH FLOW panel:**
- Braille line chart via `PlotextPlot` (reuse `ReportsScreen` logic)
- Income line: `color2`, expenses line: `color1`
- 6-month window, month labels on x-axis

## Navigation Architecture

Replace `TabbedContent` in `BudgetApp.compose()` with a `ContentSwitcher`. Dashboard is the default visible pane. All existing screen widgets (`AccountsScreen`, `BudgetScreen`, etc.) become panes in the switcher.

```python
# BudgetApp.compose()
yield Label("BUDGET", id="app-title")
with ContentSwitcher(initial="dashboard"):
    yield DashboardScreen(id="dashboard")
    yield AccountsScreen(id="accounts")
    yield TransactionsScreen(id="transactions")
    yield BudgetScreen(id="budget")
    yield ReportsScreen(id="reports")
    yield RulesScreen(id="rules")
yield Footer()
```

BINDINGS in `BudgetApp`:
```python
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
```

## New File

**`tui/screens/dashboard.py`** — `DashboardScreen(Static)`:
- Composes the 3-row layout using `Horizontal` + `Vertical` + `.panel` CSS class
- Loads data on mount via `SessionLocal` (same pattern as other screens)
- Month navigation updates reactive `_month: reactive[date]` which triggers `watch__month` to reload all panels
- Braille charts: reuse `apply_omarchy_theme` + `cents_to_rands` from `tui/utils/charts.py`

## Theme

No theme changes. Uses existing Ristretto/Omarchy palette from `tui/utils/theme.py`. Panel borders use `border: round {c8}` with `border_title` for labels.

## Data Sources

All data via existing services, direct `SessionLocal` (no HTTP):
- `AccountService.list_with_balances()` — accounts + balances
- `ReportingService.get_income_vs_expenses(month)` — KPI row
- `ReportingService.get_net_worth_history(1)` — net worth (latest)
- `ReportingService.get_budget_vs_actual(month)` — spending + budget panels
- `ReportingService.get_cash_flow_history(6)` — cash flow chart

## Out of Scope

- Import triggering from dashboard (use `i` key → switches to Accounts screen)
- Drill-down from dashboard panels (click to navigate)
- Month picker keyboard shortcut (use `[` / `]` or arrow keys TBD during impl)
