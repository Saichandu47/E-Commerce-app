from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.services import review_service
from app.dependencies import (
    get_db,
    get_current_user,
)


router = APIRouter(
    prefix="/reviews",
    tags=["Review"]
)


@router.post(
    "/products/{product_id}",
    response_model=schemas.ReviewResponse
)
def create_review(
    product_id: int,
    review: schemas.ReviewCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.create_review(
        db,
        current_user.id,
        product_id,
        review
    )


@router.get(
    "/products/{product_id}",
    response_model=list[schemas.ReviewResponse]
)
def get_reviews(
    product_id: int,
    db: Session = Depends(get_db)
):
    return review_service.get_reviews(
        db,
        product_id
    )


@router.patch(
    "/{review_id}",
    response_model=schemas.ReviewResponse
)
def update_review(
    review_id: int,
    review: schemas.ReviewUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.update_review(
        db,
        current_user.id,
        review_id,
        review
    )


@router.delete(
    "/{review_id}"
)
def delete_review(
    review_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.delete_review(
        db,
        current_user.id,
        review_id
    )