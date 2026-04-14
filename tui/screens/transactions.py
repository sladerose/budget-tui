"""Transactions screen — lists recent transactions with filtering and search."""

from textual.app import ComposeResult
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.transaction_service import TransactionService


class TransactionsScreen(Static):
    """Widget that displays recent transactions with filtering and search."""

    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Date", "Description", "Amount", "Type", "Category")
        # TODO: load transactions with pagination/filtering
