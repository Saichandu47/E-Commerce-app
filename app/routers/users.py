from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.services import user_service
from app.dependencies import (
    get_db,
    get_current_user,
    get_current_admin,
)


router = APIRouter(
    prefix="/users",
    tags=["User"]
)


@router.get(
    "/me",
    response_model=schemas.UserResponse
)
def get_profile(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return user_service.get_profile(
        db,
        current_user.id
    )


@router.patch(
    "/me",
    response_model=schemas.UserResponse
)
def update_profile(
    user: schemas.UserUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return user_service.update_profile(
        db,
        current_user.id,
        user
    )