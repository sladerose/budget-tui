import os
import sys
from pathlib import Path

# Add backend/ to sys.path so all backend code imports as 'app.*' (single namespace).
_BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

# Point DATABASE_URL at the actual DB file before any session is created.
# The backend config defaults to "sqlite:///./budget.db" (relative), which
# resolves incorrectly when the working directory is the project root.
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_BACKEND}/budget.db")

# Import all models so SQLAlchemy can resolve all relationship strings
# (e.g. Account.loan_details -> "Loan") before any query runs.
import app.db.base  # noqa: F401, E402
