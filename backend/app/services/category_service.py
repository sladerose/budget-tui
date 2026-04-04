"""
CategoryService handles creation and listing of transaction categories.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category

if TYPE_CHECKING:
    from app.schemas.category import CategoryCreate


class CategoryService:
    """Orchestrates category operations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Category]:
        """List all spending categories."""
        query = select(Category).order_by(Category.name)
        return list(self.db.scalars(query).all())

    def create(self, data: CategoryCreate) -> Category:
        """Create a new spending category."""
        category = Category(name=data.name)
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category
