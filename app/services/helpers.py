from typing import Type

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import DeclarativeBase, Session
from app import models


def get_object_or_404(
    db: Session,
    model: Type[DeclarativeBase],
    object_id: int,
):
    stmt = select(model).where(model.id == object_id)

    obj = db.scalar(stmt)

    if obj is None:
        raise HTTPException(
            status_code=404,
            detail=f"{model.__name__} not found."
        )

    return obj



def get_cart_by_user(
    db: Session,
    user_id: int,
):
    return db.scalar(
        select(models.Cart).where(
            models.Cart.user_id == user_id
        )
    )