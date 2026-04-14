"""Reports screen — spending summaries, trends, and net worth over time."""

from rich.text import Text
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
        table.add_columns("Month", "Income (R)", "Expenses (R)", "Net (R)")

        db = SessionLocal()
        try:
            service = ReportingService(db)
            results = service.get_cash_flow_history(months=6)
            for item in results:
                net_cents = item.net_savings_cents
                net_str = f"R{net_cents / 100:,.2f}"
                style = "green" if net_cents >= 0 else "red"
                net_cell = Text(net_str, style=style)
                table.add_row(
                    item.month.strftime("%b %Y"),
                    f"R{item.income_cents / 100:,.2f}",
                    f"R{item.expenses_cents / 100:,.2f}",
                    net_cell,
                )
        except Exception:
            pass
        finally:
            db.close()
