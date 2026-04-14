"""
FastAPI router for PDF statement import.

Routes:
  POST /api/v1/imports — upload and parse a bank statement PDF
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.adapters.base import DuplicateFileError, ScannedPDFError, UnsupportedBankError
from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.imports import DiscoveryResult, ImportResult
from app.services.import_service import ImportService

router = APIRouter(prefix="/api/v1/imports", tags=["imports"])


@router.post("/discover", response_model=DiscoveryResult)
async def discover_statement(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> DiscoveryResult:
    """Extract metadata from a bank statement PDF without importing it."""
    pdf_bytes = await file.read()
    try:
        result = await run_in_threadpool(ImportService(db).discover_pdf, pdf_bytes)
    except UnsupportedBankError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    return result


@router.post("/", response_model=ImportResult)
async def upload_statement(
    account_id: UUID | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> ImportResult:
    """Upload a bank statement PDF and import its transactions."""
    pdf_bytes = await file.read()

    try:
        result = await run_in_threadpool(
            ImportService(db).import_pdf, account_id, file.filename or "", pdf_bytes
        )
    except ScannedPDFError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "This PDF appears to be a scanned image. "
                "Upload a text-based PDF from your bank's online portal."
            ),
        )
    except UnsupportedBankError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except DuplicateFileError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This exact PDF has already been imported.",
        )

    return result
