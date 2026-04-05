"""
Pydantic schemas for CategoryRule read/create/update.
"""

from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class CategoryRuleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    pattern: str
    category_id: UUID
    priority: int


class CategoryRuleCreate(BaseModel):
    pattern: str
    category_id: UUID
    priority: int = 100


class CategoryRuleUpdate(BaseModel):
    pattern: str | None = None
    category_id: UUID | None = None
    priority: int | None = None


class CategoryRuleCreateResponse(BaseModel):
    """Wraps the created rule and the count of transactions automatically updated."""
    rule: CategoryRuleRead
    categorized_count: int
