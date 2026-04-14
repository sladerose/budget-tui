"""
Pydantic schemas for the import resource.

ImportResult — response body for POST /api/v1/imports
"""

from __future__ import annotations

from datetime import date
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


class DiscoveryResult(BaseModel):
    institution: str
    account_identifier: str | None
    period_start: date | None
    period_end: date | None
    is_encrypted: bool
