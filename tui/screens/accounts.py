"""Accounts screen -- lists all household bank accounts with import panel."""

from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Button, DataTable, Label, RichLog, Static
from textual import work

from backend.app.db.session import SessionLocal
from backend.app.services.account_service import AccountService
from backend.app.services.import_service import ImportService
from tui.utils.discover import discover_pdfs


class AccountsScreen(Static):
    """Widget that displays all household bank accounts with auto-scan PDF import."""

    BINDINGS = [("i", "scan_import", "Import")]

    def compose(self) -> ComposeResult:
        yield DataTable()
        with Vertical(id="import-panel"):
            yield Button("Scan & Import All", id="import-btn")
            yield Label("", id="import-found")
            yield RichLog(id="import-log", markup=True, wrap=True)

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Name", "Type", "Institution", "Identifier", "Balance")
        self._load_accounts()

        # Set border title on the import panel (btop-style box title)
        panel = self.query_one("#import-panel", Vertical)
        panel.border_title = "Import"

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
                    balance_str = "\u2014"
                table.add_row(
                    str(account.get("name", "")),
                    str(account.get("type", "")),
                    str(account.get("institution", "")),
                    str(account.get("identifier", "")),
                    balance_str,
                )
        except Exception:
            pass
        finally:
            db.close()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "import-btn":
            self.action_scan_import()

    def action_scan_import(self) -> None:
        """Discover PDFs and import them in a background worker."""
        log = self.query_one("#import-log", RichLog)
        found_label = self.query_one("#import-found", Label)
        log.clear()

        pdfs = discover_pdfs()
        if not pdfs:
            found_label.update("No PDF statement directories found.")
            return

        # Group by parent dir for display
        dirs = set(p.parent.name for p in pdfs)
        dir_names = ", ".join(sorted(dirs))
        found_label.update(f"Found: {len(pdfs)} PDFs in {dir_names}")

        # Mark all as pending
        for pdf_path in pdfs:
            log.write(f"[#72696a]\u25cf[/] {pdf_path.name} \u2014 pending")

        # Start background worker
        self._import_worker(pdfs)

    @work(thread=True)
    def _import_worker(self, pdfs: list[Path]) -> None:
        """Import each PDF in a background thread, updating the log via call_from_thread."""
        from backend.app.adapters import DuplicateFileError, ScannedPDFError, UnsupportedBankError

        log = self.query_one("#import-log", RichLog)

        for pdf_path in pdfs:
            filename = pdf_path.name
            try:
                pdf_bytes = pdf_path.read_bytes()
            except Exception as e:
                self.app.call_from_thread(
                    log.write, f"[#fd6883]\u2717[/] {filename} \u2014 read error: {e}"
                )
                continue

            db = SessionLocal()
            try:
                service = ImportService(db)
                result = service.import_pdf(
                    account_id=None, filename=filename, pdf_bytes=pdf_bytes
                )
                self.app.call_from_thread(
                    log.write,
                    f"[#adda78]\u2713[/] {filename} \u2014 {result.added} added, {result.skipped} skipped",
                )
            except DuplicateFileError:
                self.app.call_from_thread(
                    log.write, f"[#f9cc6c]\u2261[/] {filename} \u2014 duplicate"
                )
            except ScannedPDFError:
                self.app.call_from_thread(
                    log.write,
                    f"[#fd6883]\u2717[/] {filename} \u2014 scanned PDF not supported",
                )
            except UnsupportedBankError as e:
                self.app.call_from_thread(
                    log.write, f"[#fd6883]\u2717[/] {filename} \u2014 {e}"
                )
            except Exception as e:
                self.app.call_from_thread(
                    log.write, f"[#fd6883]\u2717[/] {filename} \u2014 error: {e}"
                )
            finally:
                db.close()

        # Refresh accounts table after all imports complete
        self.app.call_from_thread(self._load_accounts)
