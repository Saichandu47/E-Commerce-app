from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from app import models, schemas
from app.services.helpers import get_object_or_404


def create_category(
    db: Session,
    category: schemas.CategoryCreate
):
    existing = db.scalar(
        select(models.Category).where(
            models.Category.name == category.name
        )
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Category already exists."
        )

    db_category = models.Category(
        **category.model_dump()
    )

    db.add(db_category)
    db.commit()
    db.refresh(db_category)

    return db_category


def get_categories(
    db: Session
):
    stmt = select(models.Category)

    return db.scalars(stmt).all()


def get_category(
    db: Session,
    category_id: int
):
    return get_object_or_404(
        db=db,
        model=models.Category,
        object_id=category_id
    )


def update_category(
    db: Session,
    category_id: int,
    category: schemas.CategoryUpdate
):
    db_category = get_object_or_404(
        db=db,
        model=models.Category,
        object_id=category_id
    )

    update_data = category.model_dump(exclude_unset=True)

    # Check duplicate name only if the name is being updated
    if "name" in update_data:

        existing = db.scalar(
            select(models.Category).where(
                models.Category.name == update_data["name"],
                models.Category.id != category_id
            )
        )

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Category already exists."
            )

    for key, value in update_data.items():
        setattr(db_category, key, value)

    db.commit()
    db.refresh(db_category)

    return db_category