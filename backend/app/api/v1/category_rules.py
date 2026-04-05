"""
FastAPI router for category rule management.

Routes:
  GET    /api/v1/category-rules    — list all active rules
  POST   /api/v1/category-rules    — create a new rule (auto-applies to uncategorized)
  PATCH  /api/v1/category-rules/{id} — update a rule
  DELETE /api/v1/category-rules/{id} — soft-delete a rule
"""

from uuid import UUID
from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.deps import api_key_auth
from app.db.session import get_db
from app.schemas.category_rule import (
    CategoryRuleRead,
    CategoryRuleCreate,
    CategoryRuleUpdate,
    CategoryRuleCreateResponse,
)
from app.services.category_rule_service import CategoryRuleService

router = APIRouter(prefix="/api/v1/category-rules", tags=["category-rules"])


@router.get("/", response_model=list[CategoryRuleRead])
def list_category_rules(
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[CategoryRuleRead]:
    """List all active category rules."""
    items = CategoryRuleService(db).list()
    return [CategoryRuleRead.model_validate(i) for i in items]


@router.post(
    "/",
    response_model=CategoryRuleCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category_rule(
    data: CategoryRuleCreate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> CategoryRuleCreateResponse:
    """Create a new rule and apply it retroactively to uncategorized transactions."""
    rule, count = CategoryRuleService(db).create(data)
    return CategoryRuleCreateResponse(
        rule=CategoryRuleRead.model_validate(rule),
        categorized_count=count,
    )


@router.patch("/{rule_id}", response_model=CategoryRuleRead)
def update_category_rule(
    rule_id: UUID,
    data: CategoryRuleUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> CategoryRuleRead:
    """Update an existing category rule."""
    try:
        rule = CategoryRuleService(db).update(rule_id, data)
        return CategoryRuleRead.model_validate(rule)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category_rule(
    rule_id: UUID,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> Response:
    """Soft-delete a category rule."""
    try:
        CategoryRuleService(db).delete(rule_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
