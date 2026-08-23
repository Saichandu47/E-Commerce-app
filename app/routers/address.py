from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.services import address_service
from app.dependencies import (
    get_db,
    get_current_user,
)


router = APIRouter(
    prefix="/addresses",
    tags=["Address"]
)


@router.post(
    "/",
    response_model=schemas.AddressResponse
)
def create_address(
    address: schemas.AddressCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return address_service.create_address(
        db,
        current_user.id,
        address
    )


@router.get(
    "/",
    response_model=list[schemas.AddressResponse]
)
def get_addresses(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return address_service.get_addresses(
        db,
        current_user.id
    )


@router.get(
    "/{address_id}",
    response_model=schemas.AddressResponse
)
def get_address(
    address_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return address_service.get_address(
        db,
        current_user.id,
        address_id
    )


@router.patch(
    "/{address_id}",
    response_model=schemas.AddressResponse
)
def update_address(
    address_id: int,
    address: schemas.AddressUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return address_service.update_address(
        db,
        current_user.id,
        address_id,
        address
    )


@router.delete(
    "/{address_id}"
)
def delete_address(
    address_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return address_service.delete_address(
        db,
        current_user.id,
        address_id
    )