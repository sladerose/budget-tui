"""
FastAPI router for category management.

Routes:
  GET    /api/v1/categories        — list all categorical options
  POST   /api/v1/categories        — create a new category
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.category import CategoryRead, CategoryCreate
from app.services.category_service import CategoryService

router = APIRouter(prefix="/api/v1/categories", tags=["categories"])


@router.get("/", response_model=list[CategoryRead])
def list_categories(
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[CategoryRead]:
    """List all available spending categories."""
    items = CategoryService(db).list()
    return [CategoryRead.model_validate(i) for i in items]


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> CategoryRead:
    """Create a new manual category."""
    category = CategoryService(db).create(data)
    return CategoryRead.model_validate(category)
