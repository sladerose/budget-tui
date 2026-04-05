"""
FastAPI router for transaction split management.

Routes:
  GET    /api/v1/transactions/{id}/splits — list splits for a transaction
  PUT    /api/v1/transactions/{id}/splits — replace all splits (atomic)
  DELETE /api/v1/transactions/{id}/splits/{split_id} — delete a single split
"""

from uuid import UUID
from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.transaction import TransactionSplitRead
from app.schemas.transaction_split import TransactionSplitCreate
from app.services.transaction_split_service import TransactionSplitService

router = APIRouter(prefix="/api/v1/transactions", tags=["transaction-splits"])


@router.get("/{transaction_id}/splits", response_model=list[TransactionSplitRead])
def list_splits(
    transaction_id: UUID,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[TransactionSplitRead]:
    """List all splits for a specific transaction."""
    items = TransactionSplitService(db).list_for_transaction(transaction_id)
    return [TransactionSplitRead.model_validate(i) for i in items]


@router.put("/{transaction_id}/splits", response_model=list[TransactionSplitRead])
def replace_splits(
    transaction_id: UUID,
    data: list[TransactionSplitCreate],
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[TransactionSplitRead]:
    """
    Replace all splits for a transaction.
    Validation: Sum of split amounts must equal absolute transaction amount.
    """
    try:
        splits = TransactionSplitService(db).replace_all(transaction_id, data)
        return [TransactionSplitRead.model_validate(s) for s in splits]
    except ValueError as e:
        # Sum mismatch or not found
        if "sum" in str(e).lower():
            raise HTTPException(status_code=422, detail=str(e))
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{transaction_id}/splits/{split_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_split(
    transaction_id: UUID,
    split_id: UUID,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> Response:
    """Soft-delete a specific split."""
    try:
        TransactionSplitService(db).delete(transaction_id, split_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
