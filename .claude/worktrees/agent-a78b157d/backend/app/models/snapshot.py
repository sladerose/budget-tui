"""
AccountSnapshot model — a point-in-time balance record for an account.

Used for net-worth tracking and loan balance history.
Balances are stored as integer cents (D-14).
"""

import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from app.db.base_class import Base, TimestampMixin, uuid_pk


class AccountSnapshot(Base, TimestampMixin):
    """A recorded account balance at a specific date."""

    id: Mapped[uuid_pk]

    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("account.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Integer cents — never float (D-14)
    balance_cents: Mapped[int] = mapped_column(Integer, nullable=False)

    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
