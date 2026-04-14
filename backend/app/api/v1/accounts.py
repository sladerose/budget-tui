"""
FastAPI router for account management endpoints.

Routes:
  POST   /api/v1/accounts        — create account
  GET    /api/v1/accounts        — list accounts with balances
  DELETE /api/v1/accounts/{id}   — soft-delete account
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.account import AccountCreate, AccountRead, AccountUpdate, GapRead
from app.services.account_service import AccountService
from app.services.gap_service import GapService

router = APIRouter(prefix="/api/v1/accounts", tags=["accounts"])


@router.post("/", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(
    data: AccountCreate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> AccountRead:
    """Create a new bank account."""
    account = AccountService(db).create(data)
    return AccountRead(
        id=account.id,
        name=account.name,
        type=account.type,
        institution=account.institution,
        account_identifier=account.account_identifier,
        balance_cents=None,
        last_import_date=None,
    )


@router.patch("/{account_id}", response_model=AccountRead)
def update_account(
    account_id: UUID,
    data: AccountUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> AccountRead:
    """Update an existing bank account."""
    account = AccountService(db).update(account_id, data)
    # Re-fetch balances for consistent response
    all_accounts = AccountService(db).list_with_balances()
    account_data = next(a for a in all_accounts if a["id"] == account.id)
    return AccountRead(**account_data)


@router.get("/", response_model=list[AccountRead])
def list_accounts(
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[AccountRead]:
    """List all accounts with their latest balance and last import date."""
    items = AccountService(db).list_with_balances()
    return [AccountRead(**item) for item in items]


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    account_id: UUID,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> None:
    """Soft-delete an account by ID."""
    AccountService(db).soft_delete(account_id)


@router.get("/{account_id}/gaps", response_model=list[GapRead])
def get_account_gaps(
    account_id: UUID,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[GapRead]:
    """Identify missing statement months for an account."""
    return GapService(db).get_account_gaps(account_id)
