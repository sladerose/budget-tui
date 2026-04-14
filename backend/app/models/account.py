"""
Account model — represents a single bank account (cheque, savings, loan, etc.).
"""

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.loan import Loan

import enum

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, SoftDeleteMixin, TimestampMixin, uuid_pk


class AccountType(str, enum.Enum):
    CHEQUE = "CHEQUE"
    SAVINGS = "SAVINGS"
    LOAN = "LOAN"


class Account(Base, TimestampMixin, SoftDeleteMixin):
    """A bank account belonging to the household."""

    id: Mapped[uuid_pk]
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[AccountType] = mapped_column(nullable=False)
    institution: Mapped[str] = mapped_column(String(255), nullable=False)
    account_identifier: Mapped[str | None] = mapped_column(String(255), nullable=True)
    balance_cents: Mapped[int] = mapped_column(default=0)

    # --- Relationships ---
    loan_details: Mapped["Loan | None"] = relationship(back_populates="account", uselist=False)
