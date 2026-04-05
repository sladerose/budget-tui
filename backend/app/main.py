from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db import base  # Ensure all models are registered for SQLAlchemy
from app.api.v1.accounts import router as accounts_router
from app.api.v1.imports import router as imports_router
from app.api.v1.transactions import router as transactions_router
from app.api.v1.categories import router as categories_router
from app.api.v1.category_rules import router as category_rules_router
from app.api.v1.transaction_splits import router as transaction_splits_router
from app.api.v1.budgets import router as budgets_router
from app.api.v1.reporting import router as reporting_router
from app.api.v1.loans import router as loans_router
from app.core.config import settings
from app.db.session import get_db

app = FastAPI(title="Budget Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Return API and database connectivity status."""
    db_ok = False
    try:
        db.execute(text("SELECT 1")).scalar()
        db_ok = True
    except Exception:
        db_ok = False

    return {"status": "ok", "db": "connected" if db_ok else "error"}


@app.get("/api/v1/verify-key", dependencies=[Depends(api_key_auth)])
def verify_key():
    return {"message": "API key is valid"}


app.include_router(accounts_router)
app.include_router(imports_router)
app.include_router(transactions_router)
app.include_router(categories_router)
app.include_router(category_rules_router)
app.include_router(transaction_splits_router)
app.include_router(budgets_router)
app.include_router(reporting_router)
app.include_router(loans_router)
