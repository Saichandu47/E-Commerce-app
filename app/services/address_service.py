from sqlalchemy.orm import Session
from sqlalchemy import select, update
from fastapi import HTTPException

from app import models, schemas
from app.services.helpers import get_object_or_404


def create_address(
    db: Session,
    user_id: int,
    address: schemas.AddressCreate,
):
    if address.is_default:
        db.execute(
            update(models.Address)
            .where(models.Address.user_id == user_id)
            .values(is_default=False)
        )

    db_address = models.Address(
        **address.model_dump(),
        user_id=user_id,
    )

    db.add(db_address)
    db.commit()
    db.refresh(db_address)

    return db_address


def get_addresses(
    db: Session,
    user_id: int,
):
    return db.scalars(
        select(models.Address).where(
            models.Address.user_id == user_id
        )
    ).all()


def get_address(
    db: Session,
    user_id: int,
    address_id: int,
):
    db_address = get_object_or_404(
        db=db,
        model=models.Address,
        object_id=address_id,
    )

    if db_address.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    return db_address


def update_address(
    db: Session,
    user_id: int,
    address_id: int,
    address: schemas.AddressUpdate,
):
    db_address = get_object_or_404(
        db=db,
        model=models.Address,
        object_id=address_id,
    )

    if db_address.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    update_data = address.model_dump(
        exclude_unset=True
    )

    if update_data.get("is_default"):

        db.execute(
            update(models.Address)
            .where(models.Address.user_id == user_id)
            .values(is_default=False)
        )

    for key, value in update_data.items():
        setattr(db_address, key, value)

    db.commit()
    db.refresh(db_address)

    return db_address


def delete_address(
    db: Session,
    user_id: int,
    address_id: int,
):
    db_address = get_object_or_404(
        db=db,
        model=models.Address,
        object_id=address_id,
    )

    if db_address.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    db.delete(db_address)
    db.commit()

    return {
        "message": "Address deleted successfully."
    }