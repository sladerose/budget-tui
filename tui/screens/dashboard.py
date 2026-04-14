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
