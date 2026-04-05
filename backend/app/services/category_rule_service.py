"""
CategoryRuleService handles CRUD for categorization rules.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.category_rule import CategoryRule
from app.services.categorization_service import CategorizationService

if TYPE_CHECKING:
    from app.schemas.category_rule import CategoryRuleCreate, CategoryRuleUpdate


class CategoryRuleService:
    """Orchestrates category rule operations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[CategoryRule]:
        """List all active category rules ordered by priority."""
        # Note: Soft-delete filter is handled globally by SQLAlchemy's do_orm_execute
        query = select(CategoryRule).order_by(CategoryRule.priority.asc())
        return list(self.db.scalars(query).all())

    def create(self, data: CategoryRuleCreate) -> tuple[CategoryRule, int]:
        """
        Create a new rule and immediately apply it to all uncategorized transactions.
        Returns (rule, count_categorized).
        """
        rule = CategoryRule(
            pattern=data.pattern,
            category_id=data.category_id,
            priority=data.priority,
        )
        self.db.add(rule)
        self.db.flush()  # Ensure rule has ID and is visible for categorization

        # Apply new ruleset to uncategorized transactions
        count = CategorizationService(self.db).categorize_all_uncategorized()

        self.db.commit()
        self.db.refresh(rule)
        return rule, count

    def update(self, rule_id: UUID, data: CategoryRuleUpdate) -> CategoryRule:
        """Update an existing category rule."""
        query = select(CategoryRule).where(CategoryRule.id == rule_id)
        rule = self.db.scalar(query)
        if not rule:
            raise ValueError(f"Category rule not found: {rule_id}")

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(rule, field, value)

        self.db.commit()
        self.db.refresh(rule)
        return rule

    def delete(self, rule_id: UUID) -> None:
        """Soft-delete a category rule."""
        query = select(CategoryRule).where(CategoryRule.id == rule_id)
        rule = self.db.scalar(query)
        if not rule:
            raise ValueError(f"Category rule not found: {rule_id}")

        rule.deleted_at = func.now()
        self.db.commit()
