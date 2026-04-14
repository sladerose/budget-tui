"""Budget screen — shows monthly budget targets vs actual spending by category."""

from textual.app import ComposeResult
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.budget_service import BudgetService


class BudgetScreen(Static):
    """Widget that displays monthly budget targets vs actual spending by category."""

    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Category", "Month", "Budget (R)", "Actual (R)", "Remaining (R)")
        # TODO: load budget vs actual for current month
