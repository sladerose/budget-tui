"""Rules screen — manage auto-categorisation rules for transaction descriptions."""

from textual.app import ComposeResult
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.category_rule_service import CategoryRuleService


class RulesScreen(Static):
    """Widget that manages auto-categorisation rules for transaction descriptions."""

    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Pattern", "Category", "Priority")
        # TODO: load category rules
