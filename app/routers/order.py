from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.services import order_service
from app.dependencies import (
    get_db,
    get_current_user,
)


router = APIRouter(
    prefix="/orders",
    tags=["Order"]
)


@router.post(
    "/",
    response_model=schemas.OrderResponse
)
def place_order(
    order: schemas.OrderCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return order_service.place_order(
        db,
        current_user.id,
        order
    )


@router.get(
    "/",
    response_model=list[schemas.OrderResponse]
)
def get_orders(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return order_service.get_orders(
        db,
        current_user.id
    )


@router.get(
    "/{order_id}",
    response_model=schemas.OrderResponse
)
def get_order(
    order_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return order_service.get_order(
        db,
        current_user.id,
        order_id
    )