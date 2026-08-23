from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.services import cart_service
from app.dependencies import (
    get_db,
    get_current_user,
)


router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)


@router.get(
    "/",
)
def get_cart(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cart_service.get_cart(
        db,
        current_user.id
    )


@router.post(
    "/items"
)
def add_item(
    item: schemas.CartItemCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cart_service.add_item(
        db,
        current_user.id,
        item
    )


@router.patch(
    "/items/{item_id}"
)
def update_quantity(
    item_id: int,
    quantity: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cart_service.update_quantity(
        db,
        current_user.id,
        item_id,
        quantity
    )


@router.delete(
    "/items/{item_id}"
)
def remove_item(
    item_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cart_service.remove_item(
        db,
        current_user.id,
        item_id
    )


@router.delete(
    "/"
)
def clear_cart(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cart_service.clear_cart(
        db,
        current_user.id
    )