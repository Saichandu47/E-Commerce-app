from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from app import schemas, models
from app.services.helpers import get_object_or_404


def get_profile(
    db: Session,
    user_id: int
):
    return get_object_or_404(
        db=db,
        model=models.User,
        object_id=user_id
    )


def update_profile(
    db: Session,
    user_id: int,
    user: schemas.UserUpdate
):
    db_user = get_object_or_404(
        db=db,
        model=models.User,
        object_id=user_id
    )

    update_data = user.model_dump(
        exclude_unset=True
    )

    # Check email uniqueness if email is being changed
    if "email" in update_data:

        existing = db.scalar(
            select(models.User).where(
                models.User.email == update_data["email"],
                models.User.id != user_id
            )
        )

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Email already exists."
            )

    # Check phone uniqueness if phone is being changed
    if "phone" in update_data:

        existing = db.scalar(
            select(models.User).where(
                models.User.phone == update_data["phone"],
                models.User.id != user_id
            )
        )

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Phone number already exists."
            )

    for key, value in update_data.items():
        setattr(db_user, key, value)

    db.commit()
    db.refresh(db_user)

    return db_user