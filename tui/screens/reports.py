"""Reports screen -- spending summaries, trends, and charts."""

from datetime import date

from rich.text import Text
from textual.app import ComposeResult
from textual.widgets import DataTable, Static
from textual_plotext import PlotextPlot

from app.db.session import SessionLocal
from app.services.reporting_service import ReportingService
from tui.utils.charts import apply_omarchy_theme, cents_to_rands


class ReportsScreen(Static):
    """Widget that displays braille charts and spending summaries."""

    def compose(self) -> ComposeResult:
        yield PlotextPlot(id="cashflow-chart")
        yield PlotextPlot(id="category-chart")
        yield DataTable()

    def on_mount(self) -> None:  # noqa: C901 (complexity acceptable for widget lifecycle)
        table = self.query_one(DataTable)
        table.add_columns("Month", "Income (R)", "Expenses (R)", "Net (R)")

        db = SessionLocal()
        try:
            service = ReportingService(db)
            results = service.get_cash_flow_history(months=6)

            # ------------------------------------------------------------------
            # Cash Flow Trend chart (line chart, 6 months)
            # ------------------------------------------------------------------
            cashflow_chart = self.query_one("#cashflow-chart", PlotextPlot)
            try:
                colors = apply_omarchy_theme(cashflow_chart.plt)
                if not results:
                    cashflow_chart.plt.text("No transaction data yet", x=0.5, y=0.5)
                else:
                    x_labels = [item.month.strftime("%b") for item in results]
                    income_y = [cents_to_rands(item.income_cents) for item in results]
                    expenses_y = [cents_to_rands(item.expenses_cents) for item in results]
                    cashflow_chart.plt.plot(
                        income_y,
                        label="Income",
                        color=colors["color2"],
                        marker="braille",
                    )
                    cashflow_chart.plt.plot(
                        expenses_y,
                        label="Expenses",
                        color=colors["color1"],
                        marker="braille",
                    )
                    ticks = list(range(1, len(x_labels) + 1))
                    cashflow_chart.plt.xticks(ticks, x_labels)
                    cashflow_chart.plt.title("Cash Flow -- 6 Months")
                    cashflow_chart.plt.ylabel("Rands")
                cashflow_chart.refresh()
            except Exception:
                pass

            # ------------------------------------------------------------------
            # Spending by Category chart (horizontal bar, current month)
            # ------------------------------------------------------------------
            category_chart = self.query_one("#category-chart", PlotextPlot)
            try:
                colors = apply_omarchy_theme(category_chart.plt)
                budget_data = service.get_budget_vs_actual(date.today().replace(day=1))
                if not budget_data:
                    category_chart.plt.text("No spending data yet", x=0.5, y=0.5)
                else:
                    top_cats = budget_data[:8]
                    labels = [item.category_name[:12] for item in top_cats]
                    values = [cents_to_rands(item.actual_cents) for item in top_cats]
                    category_chart.plt.bar(
                        labels,
                        values,
                        color=colors["accent"],
                        orientation="horizontal",
                    )
                    category_chart.plt.title("Spending by Category -- This Month")
                category_chart.refresh()
            except Exception:
                pass

            # ------------------------------------------------------------------
            # DataTable -- monthly summary (existing logic preserved)
            # ------------------------------------------------------------------
            for item in (results or []):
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
