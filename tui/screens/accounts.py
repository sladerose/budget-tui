"""Accounts screen — lists all household bank accounts with current balances."""

import os

from textual.app import ComposeResult
from textual.widgets import DataTable, Input, Label, Static

from backend.app.db.session import SessionLocal
from backend.app.services.account_service import AccountService
from backend.app.services.import_service import ImportService


class AccountsScreen(Static):
    """Widget that displays all household bank accounts with current balances."""

    def compose(self) -> ComposeResult:
        yield DataTable()
        yield Input(placeholder="Enter PDF file path to import...", id="pdf-path")
        yield Label("", id="import-status")

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Name", "Type", "Institution", "Identifier", "Balance")
        self._load_accounts()

    def _load_accounts(self) -> None:
        table = self.query_one(DataTable)
        table.clear()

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

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id != "pdf-path":
            return
        pdf_path = event.value.strip()
        if not pdf_path:
            return

        status = self.query_one("#import-status", Label)

        if not os.path.isfile(pdf_path):
            status.update(f"File not found: {pdf_path}")
            return

        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        filename = os.path.basename(pdf_path)

        db = SessionLocal()
        try:
            from backend.app.adapters import (
                DuplicateFileError,
                ScannedPDFError,
                UnsupportedBankError,
            )

            service = ImportService(db)
            result = service.import_pdf(
                account_id=None, filename=filename, pdf_bytes=pdf_bytes
            )
            status.update(
                f"Imported: {result.added} added, {result.skipped} skipped, "
                f"reconciled={result.reconciled}"
            )
            self._load_accounts()
        except DuplicateFileError as e:
            status.update(f"Duplicate: {e}")
        except ScannedPDFError as e:
            status.update(f"Scanned PDF not supported: {e}")
        except UnsupportedBankError as e:
            status.update(f"Unsupported bank: {e}")
        except Exception as e:
            status.update(f"Error: {e}")
        finally:
            db.close()

        event.input.value = ""
