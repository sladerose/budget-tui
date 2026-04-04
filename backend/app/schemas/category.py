"""
Pydantic schemas for Category read/create.
"""

from uuid import UUID
from pydantic import BaseModel, ConfigDict


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class CategoryCreate(BaseModel):
    name: str
