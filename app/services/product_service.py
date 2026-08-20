from sqlalchemy.orm import Session
from sqlalchemy import select, update,func
from fastapi import HTTPException
from decimal import Decimal
from app import models, schemas
from app.services.helpers import get_object_or_404


def create_product(
    db: Session,
    product: schemas.ProductCreate,
):
    # Category must exist
    get_object_or_404(
        db=db,
        model=models.Category,
        object_id=product.category_id,
    )

    # Product name must be unique
    existing = db.scalar(
        select(models.Product).where(
            models.Product.name == product.name
        )
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Product already exists."
        )

    db_product = models.Product(
        **product.model_dump()
    )

    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    return db_product




def get_products(
    db: Session,
    page: int,
    limit: int,
    category_id: int | None = None,
    brand: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    sort_by: str = "created_at",
    order: str = "desc",
):
    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise HTTPException(
            status_code=400,
            detail="min_price cannot be greater than max_price."
        )

    stmt = select(models.Product)

    # Category filter
    if category_id is not None:

        get_object_or_404(
            db=db,
            model=models.Category,
            object_id=category_id,
        )

        stmt = stmt.where(
            models.Product.category_id == category_id
        )

    # Brand filter
    if brand is not None:
        stmt = stmt.where(
            models.Product.brand == brand
        )

    # Price filters
    if min_price is not None:
        stmt = stmt.where(
            models.Product.price >= min_price
        )

    if max_price is not None:
        stmt = stmt.where(
            models.Product.price <= max_price
        )

    # Count
    count_stmt = select(
        func.count()
    ).select_from(
        stmt.subquery()
    )

    total = db.scalar(count_stmt) or 0

    # Sorting
    sort_columns = {
        "price": models.Product.price,
        "name": models.Product.name,
        "created_at": models.Product.created_at,
    }

    if sort_by not in sort_columns:
        raise HTTPException(
            status_code=400,
            detail="Invalid sort field."
        )

    if order not in {"asc", "desc"}:
        raise HTTPException(
            status_code=400,
            detail="Order must be 'asc' or 'desc'."
        )

    sort_column = sort_columns[sort_by]

    if order == "asc":
        stmt = stmt.order_by(sort_column.asc())
    else:
        stmt = stmt.order_by(sort_column.desc())

    # Pagination
    offset = (page - 1) * limit

    stmt = stmt.offset(offset).limit(limit)

    products = db.scalars(stmt).all()

    pages = (total + limit - 1) // limit

    return {
        "items": products,
        "page": page,
        "limit": limit,
        "total": total,
        "pages": pages,
    }



def get_product(
    db: Session,
    product_id: int,
):
    return get_object_or_404(
        db=db,
        model=models.Product,
        object_id=product_id,
    )


def update_product(
    db: Session,
    product_id: int,
    product: schemas.ProductUpdate,
):
    db_product = get_object_or_404(
        db=db,
        model=models.Product,
        object_id=product_id,
    )

    update_data = product.model_dump(
        exclude_unset=True
    )

    # Duplicate name check
    if "name" in update_data:

        existing = db.scalar(
            select(models.Product).where(
                models.Product.name == update_data["name"],
                models.Product.id != product_id,
            )
        )

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Product already exists."
            )

    # Category validation
    if "category_id" in update_data:

        get_object_or_404(
            db=db,
            model=models.Category,
            object_id=update_data["category_id"],
        )

    for key, value in update_data.items():
        setattr(db_product, key, value)

    db.commit()
    db.refresh(db_product)

    return db_product


def add_product_image(
    db: Session,
    product_id: int,
    image: schemas.ProductImageCreate,
):
    product = get_object_or_404(
        db=db,
        model=models.Product,
        object_id=product_id,
    )

    # Only one primary image
    if image.is_primary:

        db.execute(
            update(models.ProductImage)
            .where(
                models.ProductImage.product_id == product.id
            )
            .values(is_primary=False)
        )

    db_image = models.ProductImage(
        product_id=product.id,
        image_url=image.image_url,
        is_primary=image.is_primary,
    )

    db.add(db_image)
    db.commit()
    db.refresh(db_image)

    return db_image


def get_product_images(
    db: Session,
    product_id: int,
):
    get_object_or_404(
        db=db,
        model=models.Product,
        object_id=product_id,
    )

    return db.scalars(
        select(models.ProductImage).where(
            models.ProductImage.product_id == product_id
        )
    ).all()


def update_product_image(
    db: Session,
    image_id: int,
    image: schemas.ProductImageUpdate,
):
    db_image = get_object_or_404(
        db=db,
        model=models.ProductImage,
        object_id=image_id,
    )

    update_data = image.model_dump(
        exclude_unset=True
    )

    # Only one primary image
    if update_data.get("is_primary"):

        db.execute(
            update(models.ProductImage)
            .where(
                models.ProductImage.product_id == db_image.product_id,
                models.ProductImage.id != image_id,
            )
            .values(is_primary=False)
        )

    for key, value in update_data.items():
        setattr(db_image, key, value)

    db.commit()
    db.refresh(db_image)

    return db_image


def delete_product_image(
    db: Session,
    image_id: int,
):
    db_image = get_object_or_404(
        db=db,
        model=models.ProductImage,
        object_id=image_id,
    )

    db.delete(db_image)
    db.commit()





