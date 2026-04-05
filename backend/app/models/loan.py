"""
Loan model — stores metadata for debt accounts (interest rate, term, etc.).
"""

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.account import Account

import uuid
from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.db.base_class import Base, TimestampMixin, uuid_pk


class Loan(Base, TimestampMixin):
    """Metadata for debt accounts to enable amortization and projections."""

    id: Mapped[uuid_pk]

    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("account.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    # Annual interest rate (e.g. 11.25 for 11.25%)
    interest_rate: Mapped[float] = mapped_column(Float, nullable=False)

    # The starting amount of the loan
    initial_principal_cents: Mapped[int] = mapped_column(Integer, nullable=False)

    # When the loan agreement started
    start_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Original term in months (e.g. 240 for 20 years)
    term_months: Mapped[int] = mapped_column(Integer, nullable=False)

    # The fixed monthly contractual payment
    monthly_payment_cents: Mapped[int] = mapped_column(Integer, nullable=False)

    # --- Relationships ---
    account: Mapped["Account"] = relationship(back_populates="loan_details")
