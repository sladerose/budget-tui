"""Accounts screen — lists all household bank accounts with current balances."""

from textual.app import ComposeResult
from textual.widgets import DataTable, Static

from backend.app.db.session import SessionLocal
from backend.app.services.account_service import AccountService


class AccountsScreen(Static):
    """Widget that displays all household bank accounts with current balances."""

    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Name", "Type", "Institution", "Identifier", "Balance")

        db = SessionLocal()
        try:
            service = AccountService(db)
            accounts = service.list_with_balances()
            for account in accounts:
                balance_cents = account.get("balance_cents")
                if balance_cents is not None:
                    balance_str = f"R{balance_cents / 100:.2f}"
                else:
                    balance_str = "—"
                table.add_row(
                    str(account.get("name", "")),
                    str(account.get("type", "")),
                    str(account.get("institution", "")),
                    str(account.get("identifier", "")),
                    balance_str,
                )
        except Exception:
            # Leave the table empty if DB access fails
            pass
        finally:
            db.close()
