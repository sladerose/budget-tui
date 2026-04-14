"""
Pydantic schemas for the Account resource.

AccountCreate  — request body for POST /api/v1/accounts
AccountRead    — response body for account detail
AccountListItem — item in GET /api/v1/accounts list response
"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.account import AccountType


class AccountCreate(BaseModel):
    name: str
    type: AccountType
    institution: str

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be empty")
        return v

    @field_validator("institution")
    @classmethod
    def institution_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("institution must not be empty")
        return v


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    type: AccountType
    institution: str
    account_identifier: str | None = None
    balance_cents: int | None = None
    last_import_date: date | None = None


class AccountListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    type: AccountType
    institution: str
    account_identifier: str | None = None
    balance_cents: int | None = None
    last_import_date: date | None = None


class AccountUpdate(BaseModel):
    name: str | None = None
    type: AccountType | None = None
    institution: str | None = None
    account_identifier: str | None = None


class GapRead(BaseModel):
    start_date: date
    end_date: date
