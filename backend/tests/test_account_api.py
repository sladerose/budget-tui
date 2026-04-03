"""
Integration tests for the accounts API endpoints.

Uses FastAPI TestClient with an in-memory SQLite database.
All existing ORM models are created via create_all so the full schema is available.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.db.base_class import Base
from app.db.session import get_db
from app.main import app as fastapi_app

# Ensure all ORM models are registered with Base.metadata before create_all
from app.models import account as _m_account  # noqa: F401
from app.models import budget as _m_budget  # noqa: F401
from app.models import category as _m_category  # noqa: F401
from app.models import category_rule as _m_category_rule  # noqa: F401
from app.models import import_batch as _m_import_batch  # noqa: F401
from app.models import snapshot as _m_snapshot  # noqa: F401
from app.models import transaction as _m_transaction  # noqa: F401

# ---------------------------------------------------------------------------
# In-memory DB setup
# ---------------------------------------------------------------------------

TEST_DB_URL = "sqlite:///:memory:"


def _make_test_db():
    engine = create_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture()
def client():
    """Return a TestClient backed by an isolated in-memory SQLite DB."""
    engine = _make_test_db()
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as c:
        yield c
    fastapi_app.dependency_overrides.clear()


HEADERS = {"X-API-Key": settings.API_KEY}

ACCOUNT_PAYLOAD = {
    "name": "FNB Cheque",
    "type": "CHEQUE",
    "institution": "FNB",
}


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_create_account(client):
    """POST /api/v1/accounts creates an account and returns 201 with an id."""
    response = client.post("/api/v1/accounts/", json=ACCOUNT_PAYLOAD, headers=HEADERS)
    assert response.status_code == 201
    body = response.json()
    assert "id" in body
    assert body["name"] == "FNB Cheque"
    assert body["institution"] == "FNB"
    assert body["type"] == "CHEQUE"


def test_list_accounts_empty(client):
    """GET /api/v1/accounts returns 200 and empty list when no accounts exist."""
    response = client.get("/api/v1/accounts/", headers=HEADERS)
    assert response.status_code == 200
    assert response.json() == []


def test_list_accounts_returns_created(client):
    """GET /api/v1/accounts returns the created account with null balance."""
    client.post("/api/v1/accounts/", json=ACCOUNT_PAYLOAD, headers=HEADERS)
    response = client.get("/api/v1/accounts/", headers=HEADERS)
    assert response.status_code == 200
    accounts = response.json()
    assert len(accounts) == 1
    assert accounts[0]["name"] == "FNB Cheque"
    assert accounts[0]["balance_cents"] is None


def test_delete_account(client):
    """DELETE /api/v1/accounts/{id} returns 204 and account no longer appears in list."""
    create_resp = client.post(
        "/api/v1/accounts/", json=ACCOUNT_PAYLOAD, headers=HEADERS
    )
    account_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/v1/accounts/{account_id}", headers=HEADERS)
    assert delete_resp.status_code == 204

    list_resp = client.get("/api/v1/accounts/", headers=HEADERS)
    assert list_resp.json() == []


def test_auth_required(client):
    """GET /api/v1/accounts without X-API-Key returns 403."""
    response = client.get("/api/v1/accounts/")
    assert response.status_code == 403
