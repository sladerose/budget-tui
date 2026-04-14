"""Household Budget TUI -- main application entry point."""

from textual.app import App, ComposeResult
from textual.widgets import Footer, Label, TabbedContent, TabPane

from tui.screens.accounts import AccountsScreen
from tui.screens.budget import BudgetScreen
from tui.screens.reports import ReportsScreen
from tui.screens.rules import RulesScreen
from tui.screens.transactions import TransactionsScreen
from tui.utils.theme import generate_tcss, get_omarchy_colors


class BudgetApp(App):
    """Household Budget TUI application with tabbed domain screens."""

    TITLE = "Household Budget"
    CSS = generate_tcss(get_omarchy_colors())
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("i", "import_all", "Import"),
        ("r", "refresh", "Refresh"),
    ]

    def compose(self) -> ComposeResult:
        yield Label("Household Budget", id="app-title")
        with TabbedContent():
            with TabPane("Accounts"):
                yield AccountsScreen()
            with TabPane("Transactions"):
                yield TransactionsScreen()
            with TabPane("Budget"):
                yield BudgetScreen()
            with TabPane("Reports"):
                yield ReportsScreen()
            with TabPane("Rules"):
                yield RulesScreen()
        yield Footer()

    def action_import_all(self) -> None:
        """Switch to Accounts tab and trigger scan import."""
        tabbed = self.query_one(TabbedContent)
        tabbed.active = "tab-1"
        self.query_one(AccountsScreen).action_scan_import()

    def action_refresh(self) -> None:
        """Refresh accounts data."""
        self.query_one(AccountsScreen)._load_accounts()


if __name__ == "__main__":
    app = BudgetApp()
    app.run()
