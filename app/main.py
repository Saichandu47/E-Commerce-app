from fastapi import FastAPI
from app.database import Base, engine

from app.routers import (
    category,
    product,
    users,
    address,
    cart,
    order,
    review,
    auth
)

Base.metadata.create_all(engine)

app = FastAPI(
    title="E-Commerce API"
)

app.include_router(auth.router)

app.include_router(category.router)
app.include_router(product.router)
app.include_router(users.router)
app.include_router(address.router)
app.include_router(cart.router)
app.include_router(order.router)
app.include_router(review.router)