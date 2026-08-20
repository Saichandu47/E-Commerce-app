from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from app import models, schemas
from app.services.helpers import get_object_or_404


def create_review(
    db: Session,
    user_id: int,
    product_id: int,
    review: schemas.ReviewCreate,
):
    # Product must exist
    get_object_or_404(
        db=db,
        model=models.Product,
        object_id=product_id,
    )

    # User must have purchased the product
    purchased = db.scalar(
        select(models.OrderItem)
        .join(models.Order)
        .where(
            models.Order.user_id == user_id,
            models.OrderItem.product_id == product_id,
        )
    )

    if purchased is None:
        raise HTTPException(
            status_code=400,
            detail="You can review only products you have purchased."
        )

    # User can review only once
    existing = db.scalar(
        select(models.Review).where(
            models.Review.user_id == user_id,
            models.Review.product_id == product_id,
        )
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="You have already reviewed this product."
        )

    db_review = models.Review(
        description=review.description,
        rating=review.rating,
        user_id=user_id,
        product_id=product_id,
    )

    db.add(db_review)
    db.commit()
    db.refresh(db_review)

    return db_review




def get_reviews(
    db: Session,
    product_id: int,
):
    get_object_or_404(
        db=db,
        model=models.Product,
        object_id=product_id,
    )

    return db.scalars(
        select(models.Review).where(
            models.Review.product_id == product_id
        )
    ).all()


def update_review(
    db: Session,
    user_id: int,
    review_id: int,
    review: schemas.ReviewUpdate,
):
    db_review = get_object_or_404(
        db=db,
        model=models.Review,
        object_id=review_id,
    )

    if db_review.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    update_data = review.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(db_review, key, value)

    db.commit()
    db.refresh(db_review)

    return db_review


def delete_review(
    db: Session,
    user_id: int,
    review_id: int,
):
    db_review = get_object_or_404(
        db=db,
        model=models.Review,
        object_id=review_id,
    )

    if db_review.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    db.delete(db_review)
    db.commit()

    return {
        "message": "Review deleted successfully."
    }