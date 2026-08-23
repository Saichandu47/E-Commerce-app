from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.services import category_service
from app.dependencies import (
    get_db,
    get_current_admin,
)


router = APIRouter(
    prefix="/categories",
    tags=["Category"]
)


@router.post(
    "/",
    response_model=schemas.CategoryResponse,
)
def create_category(
    category: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    return category_service.create_category(
        db=db,
        category=category,
    )


@router.get(
    "/",
    response_model=list[schemas.CategoryResponse],
)
def get_categories(
    db: Session = Depends(get_db),
):
    return category_service.get_categories(
        db=db,
    )


@router.get(
    "/{id}",
    response_model=schemas.CategoryResponse,
)
def get_category(
    id: int,
    db: Session = Depends(get_db),
):
    return category_service.get_category(
        db=db,
        category_id=id,
    )


@router.patch(
    "/{id}",
    response_model=schemas.CategoryResponse,
)
def update_category(
    id: int,
    category: schemas.CategoryUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    return category_service.update_category(
        db=db,
        category_id=id,
        category=category,
    )