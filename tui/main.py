"""Household Budget TUI — main application entry point."""

from textual.app import App, ComposeResult
from textual.widgets import TabbedContent, TabPane

from tui.screens.accounts import AccountsScreen
from tui.screens.budget import BudgetScreen
from tui.screens.reports import ReportsScreen
from tui.screens.rules import RulesScreen
from tui.screens.transactions import TransactionsScreen


class BudgetApp(App):
    """Household Budget TUI application with tabbed domain screens."""

    TITLE = "Household Budget"
    CSS_PATH = None
    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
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


if __name__ == "__main__":
    app = BudgetApp()
    app.run()
