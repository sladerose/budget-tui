"""
GapService — logic for identifying missing statement periods for an account.
"""

from __future__ import annotations

from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.import_batch import ImportBatch
from app.schemas.account import GapRead


class GapService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_account_gaps(self, account_id: UUID) -> list[GapRead]:
        """
        Identify holes in import_batches for a given account.

        Algorithm:
          1. Fetch all ImportBatches for account_id, ordered by period_start.
          2. Iterate through: gap exists if batch[n].period_end + 1 day < batch[n+1].period_start.
          3. Also identify the 'latest gap' if the most recent statement ended before 'today'.
        """
        stmt = (
            select(ImportBatch)
            .where(ImportBatch.account_id == account_id)
            .order_by(ImportBatch.period_start.asc())
        )
        batches = self.db.execute(stmt).scalars().all()

        if not batches:
            return []

        gaps: list[GapRead] = []

        # Iterate and find internal gaps
        for i in range(len(batches) - 1):
            current_end = batches[i].period_end
            next_start = batches[i+1].period_start

            # If there's more than 1 day between end of one and start of next, it's a gap
            if current_end and next_start and (next_start - current_end).days > 1:
                gaps.append(
                    GapRead(
                        start_date=current_end + timedelta(days=1),
                        end_date=next_start - timedelta(days=1),
                    )
                )

        return gaps
