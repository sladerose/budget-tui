"""Allow running as `python -m tui` from project root."""
from tui.main import BudgetApp

app = BudgetApp()
app.run()
