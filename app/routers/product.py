from decimal import Decimal

from fastapi import (
    APIRouter,
    Depends,
    Query,
)
from sqlalchemy.orm import Session

from app import schemas
from app.services import product_service
from app.dependencies import (
    get_db,
    get_current_admin,
)


router = APIRouter(
    prefix="/products",
    tags=["Product"]
)


@router.post(
    "/",
    response_model=schemas.ProductResponse
)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return product_service.create_product(
        db,
        product
    )


@router.get(
    "/",
    response_model=list[schemas.ProductResponse]
)
def get_products(
    page: int = Query(
        1,
        ge=1
    ),
    limit: int = Query(
        10,
        ge=1,
        le=100
    ),
    category_id: int | None = Query(None),
    brand: str | None = Query(None),
    min_price: Decimal | None = Query(
        None,
        ge=0
    ),
    max_price: Decimal | None = Query(
        None,
        ge=0
    ),
    sort_by: str = Query("created_at"),
    order: str = Query("desc"),
    db: Session = Depends(get_db)
):
    return product_service.get_products(
        db=db,
        page=page,
        limit=limit,
        category_id=category_id,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        order=order
    )


@router.get(
    "/{product_id}",
    response_model=schemas.ProductResponse
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    return product_service.get_product(
        db,
        product_id
    )


@router.patch(
    "/{product_id}",
    response_model=schemas.ProductResponse
)
def update_product(
    product_id: int,
    product: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return product_service.update_product(
        db,
        product_id,
        product
    )


@router.post(
    "/{product_id}/images",
    response_model=schemas.ProductImageResponse
)
def add_product_image(
    product_id: int,
    image: schemas.ProductImageCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return product_service.add_product_image(
        db,
        product_id,
        image
    )


@router.get(
    "/{product_id}/images",
    response_model=list[schemas.ProductImageResponse]
)
def get_product_images(
    product_id: int,
    db: Session = Depends(get_db)
):
    return product_service.get_product_images(
        db,
        product_id
    )


@router.patch(
    "/images/{image_id}",
    response_model=schemas.ProductImageResponse
)
def update_product_image(
    image_id: int,
    image: schemas.ProductImageUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return product_service.update_product_image(
        db,
        image_id,
        image
    )


@router.delete(
    "/images/{image_id}"
)
def delete_product_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return product_service.delete_product_image(
        db,
        image_id
    )