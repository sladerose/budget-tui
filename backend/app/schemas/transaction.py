"""
Pydantic schemas for Transaction read/update and Split details.
"""

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict
from app.models.transaction import TransactionType


class TransactionSplitRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: UUID
    amount_cents: int
    memo: str | None


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    account_id: UUID
    category_id: UUID | None
    date: date
    description: str
    amount_cents: int
    type: TransactionType
    splits: list[TransactionSplitRead] = []


class TransactionUpdate(BaseModel):
    category_id: UUID | None = None
    description: str | None = None
    notes: str | None = None
