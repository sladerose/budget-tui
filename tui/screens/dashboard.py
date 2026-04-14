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
from tui.utils.charts import apply_omarchy_theme, cents_to_rands


def _fmt_rands(cents: int) -> str:
    """Format integer cents as 'R X,XXX,XXX' string."""
    rands = abs(cents) / 100
    prefix = "-R" if cents < 0 else "R"
    return f"{prefix} {rands:,.0f}"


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


class DashboardScreen(Static):
    """Single-pane dashboard: KPI hero + accounts/spending + budget/cashflow."""

    BINDINGS = [
        ("[", "prev_month", "Prev month"),
        ("]", "next_month", "Next month"),
    ]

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

    def on_mount(self) -> None:
        self._load_kpis()
        self._load_accounts()
        self._load_spending()
        self._load_budget()
        self._load_cashflow()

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
        panel.update("\n".join(lines) if lines else "[dim]No accounts[/]")
        panel.border_title = "ACCOUNTS"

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
