from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from app import models, schemas
from app.services.helpers import (
    get_object_or_404,
    get_cart_by_user
)


def place_order(
    db: Session,
    user_id: int,
    order: schemas.OrderCreate
):
    # Check address
    db_address = get_object_or_404(
        db=db,
        model=models.Address,
        object_id=order.address_id
    )

    if db_address.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    # Get cart
    cart = get_cart_by_user(
        db,
        user_id
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found."
        )

    # Get cart items
    cart_items = db.scalars(
        select(models.CartItem).where(
            models.CartItem.cart_id == cart.id
        )
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty."
        )

    # Check stock
    for item in cart_items:

        if item.quantity > item.product.stock:
            raise HTTPException(
                status_code=400,
                detail=f"{item.product.name} has insufficient stock."
            )

    try:

        db_order = models.Order(
            user_id=user_id,
            address_id=order.address_id,
            total_amount=0,
            status="placed"
        )

        db.add(db_order)

        # Generate order id without committing
        db.flush()

        total_bill = 0

        for item in cart_items:

            total_bill += item.quantity * item.product.price

            order_item = models.OrderItem(
                order_id=db_order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price
            )

            db.add(order_item)

            # Reduce stock
            item.product.stock -= item.quantity

        db_order.total_amount = total_bill

        # Clear cart
        for item in cart_items:
            db.delete(item)

        db.commit()
        db.refresh(db_order)

        return db_order

    except Exception:

        db.rollback()

        raise


def get_orders(
    db: Session,
    user_id: int
):

    return db.scalars(
        select(models.Order).where(
            models.Order.user_id == user_id
        )
    ).all()


def get_order(
    db: Session,
    user_id: int,
    order_id: int
):
    db_order = get_object_or_404(
        db=db,
        model=models.Order,
        object_id=order_id
    )

    if db_order.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    return db_order