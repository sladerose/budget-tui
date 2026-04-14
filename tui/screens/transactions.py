"""Transactions screen — lists recent transactions with filtering and search."""

from datetime import date

from sqlalchemy import text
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

        db = SessionLocal()
        try:
            rows = db.execute(
                text("SELECT id, name FROM category WHERE deleted_at IS NULL")
            ).all()
            cats = {row[0]: row[1] for row in rows}
            service = TransactionService(db)
            transactions = service.list(limit=50)
            for txn in transactions:
                description = txn.description[:60] if txn.description else ""
                amount_str = f"R{txn.amount_cents / 100:,.2f}"
                txn_type = txn.type.value if txn.type else ""
                category_name = cats.get(txn.category_id, "—")
                table.add_row(
                    str(txn.date),
                    description,
                    amount_str,
                    txn_type,
                    category_name,
                )
        except Exception:
            pass
        finally:
            db.close()
