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
