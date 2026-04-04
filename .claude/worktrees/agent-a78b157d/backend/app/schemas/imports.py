"""
Pydantic schemas for the import resource.

ImportResult — response body for POST /api/v1/imports
"""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class ImportResult(BaseModel):
    added: int
    skipped: int
    opening_balance_cents: int
    closing_balance_cents: int
    reconciled: bool
    discrepancy_cents: int
    batch_id: UUID
