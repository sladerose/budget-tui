"""
Pydantic schemas for TransactionSplit creation.
Note: TransactionSplitRead is already defined in app.schemas.transaction.
"""

from uuid import UUID
from pydantic import BaseModel


class TransactionSplitCreate(BaseModel):
    category_id: UUID
    amount_cents: int
    memo: str | None = None
