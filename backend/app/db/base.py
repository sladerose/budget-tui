"""
Model registry for Alembic autogenerate support.

Import Base and ALL models here so that Alembic's target_metadata
is aware of the full schema.  Any model not imported here will be
invisible to autogenerate and will not appear in migrations.
"""

# Re-export Base so callers can use app.db.base.Base if needed
from app.db.base_class import Base  # noqa: F401

# --- Models ---
# Every model module must be imported so SQLAlchemy registers the
# table in Base.metadata before Alembic inspects it.
from app.models.account import Account  # noqa: F401
from app.models.budget import Budget  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.category_rule import CategoryRule  # noqa: F401
from app.models.import_batch import ImportBatch  # noqa: F401
from app.models.loan import Loan  # noqa: F401
from app.models.snapshot import AccountSnapshot  # noqa: F401
from app.models.transaction import Transaction  # noqa: F401
from app.models.transaction_split import TransactionSplit  # noqa: F401
