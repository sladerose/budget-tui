"""
CategorizationService handles the automatic assignment of categories to transactions
based on user-defined CategoryRules (regex/substring matching).
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category_rule import CategoryRule
from app.models.transaction import Transaction

if TYPE_CHECKING:
    pass


class CategorizationService:
    """Orchestrates automatic categorization logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def apply_rules_to_transaction(self, transaction: Transaction) -> bool:
        """
        Attempts to find a matching rule for the given transaction.
        Returns True if a category was assigned, False otherwise.
        """
        # 1. Fetch all active rules ordered by priority (lower is higher priority)
        query = select(CategoryRule).where(CategoryRule.deleted_at.is_(None)).order_by(CategoryRule.priority.asc())
        rules = self.db.scalars(query).all()

        for rule in rules:
            try:
                # Attempt regex match (case-insensitive)
                if re.search(rule.pattern, transaction.description, re.IGNORECASE):
                    transaction.category_id = rule.category_id
                    return True
            except re.error:
                # Fallback to simple substring match if regex is invalid
                if rule.pattern.lower() in transaction.description.lower():
                    transaction.category_id = rule.category_id
                    return True

        return False

    def categorize_all_uncategorized(self) -> int:
        """
        Runs categorization on all transactions that currently have no category.
        Returns the count of transactions updated.
        """
        query = select(Transaction).where(Transaction.category_id.is_(None))
        transactions = self.db.scalars(query).all()
        
        count = 0
        for tx in transactions:
            if self.apply_rules_to_transaction(tx):
                count += 1
        
        if count > 0:
            self.db.commit()
            
        return count
