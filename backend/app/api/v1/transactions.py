"""
FastAPI router for transaction management.

Routes:
  GET    /api/v1/transactions        — list transactions with filters/pagination
  PATCH  /api/v1/transactions/{id}   — update transaction category/metadata
"""

from __future__ import annotations

import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.transaction import TransactionRead, TransactionUpdate
from app.services.transaction_service import TransactionService

router = APIRouter(prefix="/api/v1/transactions", tags=["transactions"])


@router.get("/", response_model=list[TransactionRead])
def list_transactions(
    account_id: uuid.UUID | None = Query(None),
    category_id: uuid.UUID | None = Query(None),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    search: str | None = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[TransactionRead]:
    """List transactions with optional filters and pagination."""
    items = TransactionService(db).list(
        account_id=account_id,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
        search=search,
        limit=limit,
        offset=offset,
    )
    return [TransactionRead.model_validate(i) for i in items]


@router.patch("/{transaction_id}", response_model=TransactionRead)
def patch_transaction(
    transaction_id: uuid.UUID,
    data: TransactionUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> TransactionRead:
    """Update transaction category or other editable fields."""
    try:
        transaction = TransactionService(db).patch(transaction_id, data)
        return TransactionRead.model_validate(transaction)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
