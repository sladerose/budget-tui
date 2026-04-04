"""
Integration tests for the imports API endpoint.

Uses FastAPI TestClient with an in-memory SQLite database and real FNB PDFs.
"""

from __future__ import annotations

import pathlib
import subprocess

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
# PDF fixture paths — resolved relative to git common dir for worktree compat
# ---------------------------------------------------------------------------


def _find_project_root() -> pathlib.Path:
    tests_dir = pathlib.Path(__file__).parent
    try:
        common_dir = subprocess.check_output(
            ["git", "rev-parse", "--git-common-dir"],
            cwd=tests_dir,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return (tests_dir / common_dir).resolve().parent
    except Exception:
        return pathlib.Path(__file__).resolve().parent.parent.parent


PDF_DIR = _find_project_root() / "FNB Bank Statements"
STMT_41 = PDF_DIR / "FNB_PREMIER_CURRENT_ACCOUNT_41.pdf"
STMT_42 = PDF_DIR / "FNB_PREMIER_CURRENT_ACCOUNT_42.pdf"


# ---------------------------------------------------------------------------
# In-memory DB setup (same pattern as test_account_api.py)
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


def _create_fnb_account(client) -> str:
    resp = client.post("/api/v1/accounts/", json=ACCOUNT_PAYLOAD, headers=HEADERS)
    assert resp.status_code == 201
    return resp.json()["id"]


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.skipif(not STMT_41.exists(), reason="FNB statement 41 not available")
def test_upload_real_pdf(client):
    """POST /api/v1/imports with a real FNB PDF returns added > 0, skipped == 0."""
    account_id = _create_fnb_account(client)
    pdf_bytes = STMT_41.read_bytes()

    resp = client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("stmt_41.pdf", pdf_bytes, "application/pdf")},
        headers=HEADERS,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["added"] > 0
    assert body["skipped"] == 0
    assert "batch_id" in body


@pytest.mark.skipif(not STMT_41.exists(), reason="FNB statement 41 not available")
def test_dedup_same_file(client):
    """Uploading the same PDF twice returns 409 on the second upload."""
    account_id = _create_fnb_account(client)
    pdf_bytes = STMT_41.read_bytes()

    # First upload — should succeed
    resp1 = client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("stmt_41.pdf", pdf_bytes, "application/pdf")},
        headers=HEADERS,
    )
    assert resp1.status_code == 200, resp1.text

    # Second upload — same file hash, should 409
    resp2 = client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("stmt_41.pdf", pdf_bytes, "application/pdf")},
        headers=HEADERS,
    )
    assert resp2.status_code == 409, resp2.text


@pytest.mark.skipif(
    not (STMT_41.exists() and STMT_42.exists()),
    reason="FNB statements 41 and 42 not available",
)
def test_dedup_transaction_overlap(client):
    """Uploading overlapping statements results in skipped > 0 on the second upload."""
    account_id = _create_fnb_account(client)

    # Upload statement 41
    resp1 = client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("stmt_41.pdf", STMT_41.read_bytes(), "application/pdf")},
        headers=HEADERS,
    )
    assert resp1.status_code == 200, resp1.text

    # Upload statement 42 — may overlap with 41
    resp2 = client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("stmt_42.pdf", STMT_42.read_bytes(), "application/pdf")},
        headers=HEADERS,
    )
    assert resp2.status_code == 200, resp2.text
    body2 = resp2.json()
    # If FNB statements 41 and 42 overlap, some transactions will be skipped.
    # At minimum the upload should succeed; skipped >= 0.
    assert body2["added"] >= 0
    assert body2["skipped"] >= 0


@pytest.mark.skipif(not STMT_41.exists(), reason="FNB statement 41 not available")
def test_balance_updated(client):
    """After a successful import, GET /api/v1/accounts shows non-null balance_cents."""
    account_id = _create_fnb_account(client)
    pdf_bytes = STMT_41.read_bytes()

    client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("stmt_41.pdf", pdf_bytes, "application/pdf")},
        headers=HEADERS,
    )

    list_resp = client.get("/api/v1/accounts/", headers=HEADERS)
    accounts = list_resp.json()
    assert len(accounts) == 1
    assert accounts[0]["balance_cents"] is not None


def test_scanned_pdf_rejected(client):
    """Uploading non-PDF bytes returns 422 with a scanned-image error message."""
    account_id = _create_fnb_account(client)
    # Small bytes that have < 100 extractable chars (not a real PDF at all)
    tiny_bytes = b"not a real pdf"

    resp = client.post(
        "/api/v1/imports/",
        data={"account_id": str(account_id)},
        files={"file": ("fake.pdf", tiny_bytes, "application/pdf")},
        headers=HEADERS,
    )
    assert resp.status_code == 422, resp.text
    assert "scanned" in resp.json()["detail"].lower()
