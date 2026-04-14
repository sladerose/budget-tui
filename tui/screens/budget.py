"""Budget screen — shows monthly budget targets vs actual spending by category."""

from datetime import date

from rich.text import Text
from textual.app import ComposeResult
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.reporting_service import ReportingService


class BudgetScreen(Static):
    """Widget that displays monthly budget targets vs actual spending by category."""

    def compose(self) -> ComposeResult:
        month_label = date.today().strftime("%B %Y")
        yield Static(f"Budget: {month_label}", id="budget-header")
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Category", "Budget (R)", "Spent (R)", "Remaining (R)")

        db = SessionLocal()
        try:
            service = ReportingService(db)
            results = service.get_budget_vs_actual(date.today())
            for item in results:
                remaining_cents = item.variance_cents
                remaining_str = f"R{remaining_cents / 100:,.2f}"
                style = "green" if remaining_cents >= 0 else "red"
                remaining_cell = Text(remaining_str, style=style)
                table.add_row(
                    item.category_name,
                    f"R{item.budget_cents / 100:,.2f}",
                    f"R{item.actual_cents / 100:,.2f}",
                    remaining_cell,
                )
        except Exception:
            pass
        finally:
            db.close()
