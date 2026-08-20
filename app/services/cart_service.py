from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from app import models, schemas
from app.services.helpers import (
    get_object_or_404,
    get_cart_by_user,
)


def get_cart(
    db: Session,
    user_id: int,
):
    return get_cart_by_user(
        db,
        user_id,
    )


def add_item(
    db: Session,
    user_id: int,
    item: schemas.CartItemCreate,
):
    product = get_object_or_404(
        db=db,
        model=models.Product,
        object_id=item.product_id,
    )

    if product.stock <= 0:
        raise HTTPException(
            status_code=400,
            detail="Product is out of stock."
        )

    cart = get_cart_by_user(
        db,
        user_id,
    )

    if cart is None:
        cart = models.Cart(
            user_id=user_id
        )

        db.add(cart)
        db.commit()
        db.refresh(cart)

    cart_item = db.scalar(
        select(models.CartItem).where(
            models.CartItem.cart_id == cart.id,
            models.CartItem.product_id == product.id,
        )
    )

    if cart_item:

        if cart_item.quantity + item.quantity > product.stock:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock."
            )

        cart_item.quantity += item.quantity

        db.commit()
        db.refresh(cart_item)

        return cart_item

    if item.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock."
        )

    db_cart_item = models.CartItem(
        cart_id=cart.id,
        product_id=product.id,
        quantity=item.quantity,
    )

    db.add(db_cart_item)
    db.commit()
    db.refresh(db_cart_item)

    return db_cart_item


def update_quantity(
    db: Session,
    user_id: int,
    item_id: int,
    quantity: int,
):
    cart = get_cart_by_user(
        db,
        user_id,
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found."
        )

    cart_item = get_object_or_404(
        db=db,
        model=models.CartItem,
        object_id=item_id,
    )

    if cart_item.cart_id != cart.id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    product = get_object_or_404(
        db=db,
        model=models.Product,
        object_id=cart_item.product_id,
    )

    if quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1."
        )

    if quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock."
        )

    cart_item.quantity = quantity

    db.commit()
    db.refresh(cart_item)

    return cart_item


def remove_item(
    db: Session,
    user_id: int,
    item_id: int,
):
    cart = get_cart_by_user(
        db,
        user_id,
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found."
        )

    cart_item = get_object_or_404(
        db=db,
        model=models.CartItem,
        object_id=item_id,
    )

    if cart_item.cart_id != cart.id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Item removed successfully."
    }


def clear_cart(
    db: Session,
    user_id: int,
):
    cart = get_cart_by_user(
        db,
        user_id,
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found."
        )

    for item in cart.cart_items:
        db.delete(item)

    db.commit()

    return {
        "message": "Cart cleared successfully."
    }