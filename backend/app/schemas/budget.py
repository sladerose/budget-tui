"""
Pydantic schemas for Budget read/create.
"""

from datetime import date
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class BudgetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: UUID
    amount_cents: int
    month: date


class BudgetUpdate(BaseModel):
    category_id: UUID
    amount_cents: int
    month: date
