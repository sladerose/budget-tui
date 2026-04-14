"""Rules screen — manage auto-categorisation rules for transaction descriptions."""

from uuid import UUID

from sqlalchemy import text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.category_rule_service import CategoryRuleService


class RulesScreen(Static):
    """Widget that manages auto-categorisation rules for transaction descriptions."""

    BINDINGS = [Binding("d", "delete_rule", "Delete Rule")]

    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Pattern", "Category", "Priority")
        table.cursor_type = "row"

        db = SessionLocal()
        try:
            rows = db.execute(
                text("SELECT id, name FROM category WHERE deleted_at IS NULL")
            ).all()
            cats = {row[0]: row[1] for row in rows}
            service = CategoryRuleService(db)
            rules = service.list()
            for rule in rules:
                table.add_row(
                    rule.pattern,
                    cats.get(rule.category_id, "—"),
                    str(rule.priority),
                    key=str(rule.id),
                )
        except Exception:
            pass
        finally:
            db.close()

    def action_delete_rule(self) -> None:
        table = self.query_one(DataTable)
        if table.row_count == 0:
            return

        # Get the key of the currently selected row
        row_key, _ = table.coordinate_to_cell_key(table.cursor_coordinate)
        rule_id_str = row_key.value
        if not rule_id_str:
            return

        db = SessionLocal()
        try:
            service = CategoryRuleService(db)
            service.delete(UUID(rule_id_str))
            table.remove_row(rule_id_str)
        except Exception:
            pass
        finally:
            db.close()
