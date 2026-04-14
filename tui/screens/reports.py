"""Reports screen — spending summaries, trends, and net worth over time."""

from textual.app import ComposeResult
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.reporting_service import ReportingService


class ReportsScreen(Static):
    """Widget that displays spending summaries, trends, and net worth over time."""

    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Period", "Income (R)", "Expenses (R)", "Net (R)")
        # TODO: load reporting data
