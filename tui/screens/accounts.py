"""Accounts screen -- lists all household bank accounts with import panel."""

from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Button, DataTable, Label, RichLog, Static
from textual import work

from app.db.session import SessionLocal
from app.services.account_service import AccountService
from app.services.import_service import ImportService
from tui.utils.discover import discover_pdfs
from tui.utils.theme import get_omarchy_colors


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

        # Load theme colors once for use in import log markup
        self._colors = get_omarchy_colors()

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

        # Ensure colors are loaded (on_mount may not have run if called early)
        if not hasattr(self, "_colors"):
            self._colors = get_omarchy_colors()

        c_dim = self._colors["color0"]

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
            log.write(f"[{c_dim}]\u25cf[/] {pdf_path.name} \u2014 pending")

        # Start background worker
        self._import_worker(pdfs)

    @work(thread=True)
    def _import_worker(self, pdfs: list[Path]) -> None:
        """Import each PDF in a background thread, updating the log via call_from_thread."""
        from app.adapters import DuplicateFileError, ScannedPDFError, UnsupportedBankError

        log = self.query_one("#import-log", RichLog)

        # Theme-aware colors for Rich markup
        colors = self._colors if hasattr(self, "_colors") else get_omarchy_colors()
        c_ok = colors["color2"]    # green/success
        c_warn = colors["color3"]  # yellow/warning
        c_err = colors["color1"]   # red/error
        c_dim = colors["color0"]   # muted/dim

        # Batch totals for summary line
        total_added = 0
        total_skipped = 0
        total_dup_files = 0
        total_errors = 0

        for pdf_path in pdfs:
            filename = pdf_path.name
            try:
                pdf_bytes = pdf_path.read_bytes()
            except Exception as e:
                self.app.call_from_thread(
                    log.write, f"[{c_err}]\u2717[/] {filename} \u2014 read error: {e}"
                )
                total_errors += 1
                continue

            db = SessionLocal()
            try:
                service = ImportService(db)
                result = service.import_pdf(
                    account_id=None, filename=filename, pdf_bytes=pdf_bytes
                )
                total_added += result.added
                total_skipped += result.skipped

                if result.skipped > 0 and result.added > 0:
                    msg = (
                        f"[{c_ok}]\u2713[/] {filename} \u2014 "
                        f"{result.added} added, "
                        f"[{c_warn}]{result.skipped} duplicates skipped[/]"
                    )
                elif result.skipped > 0 and result.added == 0:
                    msg = (
                        f"[{c_warn}]\u2261[/] {filename} \u2014 "
                        f"all {result.skipped} transactions already imported"
                    )
                else:
                    msg = (
                        f"[{c_ok}]\u2713[/] {filename} \u2014 "
                        f"{result.added} added"
                    )
                self.app.call_from_thread(log.write, msg)

            except DuplicateFileError:
                total_dup_files += 1
                self.app.call_from_thread(
                    log.write,
                    f"[{c_warn}]\u2261[/] {filename} \u2014 already imported (identical file)",
                )
            except ScannedPDFError:
                total_errors += 1
                self.app.call_from_thread(
                    log.write,
                    f"[{c_err}]\u2717[/] {filename} \u2014 scanned PDF not supported",
                )
            except UnsupportedBankError as e:
                total_errors += 1
                self.app.call_from_thread(
                    log.write, f"[{c_err}]\u2717[/] {filename} \u2014 {e}"
                )
            except Exception as e:
                total_errors += 1
                self.app.call_from_thread(
                    log.write, f"[{c_err}]\u2717[/] {filename} \u2014 error: {e}"
                )
            finally:
                db.close()

        # Batch summary line
        summary_parts = []
        if total_added:
            summary_parts.append(f"[{c_ok}]{total_added} transactions added[/]")
        if total_skipped:
            summary_parts.append(f"[{c_warn}]{total_skipped} duplicates skipped[/]")
        if total_dup_files:
            summary_parts.append(f"[{c_warn}]{total_dup_files} files already imported[/]")
        if total_errors:
            summary_parts.append(f"[{c_err}]{total_errors} errors[/]")
        if summary_parts:
            divider = "\u2500" * 40
            summary = divider + "\n" + " | ".join(summary_parts)
            self.app.call_from_thread(log.write, summary)

        # Refresh accounts table after all imports complete
        self.app.call_from_thread(self._load_accounts)
