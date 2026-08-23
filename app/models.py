from app.database import Base
from sqlalchemy.orm import Mapped,mapped_column
from pydantic import EmailStr
from datetime import datetime
from enum import Enum
from sqlalchemy import ForeignKey,UniqueConstraint,CheckConstraint,Numeric
from sqlalchemy.orm import relationship
from decimal import Decimal



class UserRole(str,Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"



class User(Base):

    __tablename__ = "users"


    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        nullable = False
    )
    email: Mapped[str] = mapped_column(
        unique = True,
        nullable = False,
        index = True
    )
    phone: Mapped[str] = mapped_column(
        unique = True,
        nullable=False
    )
    password_hash: Mapped[str] = mapped_column(
        nullable = False
    )
    role: Mapped[UserRole]
    is_verified: Mapped[bool] = mapped_column(
        default = False
    )
    profile_image: Mapped[str | None] = mapped_column(
        nullable = True
    )
    created_at: Mapped[datetime] = mapped_column(
        default = datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        default = datetime.now,
        onupdate=datetime.now
    )

    addresses: Mapped[list["Address"]] = relationship(
        back_populates = "user",
        cascade = "all, delete-orphan"
    )

    cart: Mapped["Cart"] = relationship(
        back_populates="user"
    )
    orders: Mapped[list["Order"]]=relationship(
        back_populates="user"
    )
    reviews:Mapped[list["Review"]]=relationship(
        back_populates="user"
    )






class ADDRESS_TYPE(str,Enum):
     HOME = "home"
     WORK = "work"
     OTHER = "other"






class Address(Base):

    __tablename__ = "addresses"


    id: Mapped[int] = mapped_column(
        primary_key = True
    )
    pincode: Mapped[str] = mapped_column(
        nullable = False
    )
    landmark: Mapped[str]
    street: Mapped[str] = mapped_column(
        nullable = False
    )
    city: Mapped[str] = mapped_column(
        nullable = False
    )
    state: Mapped[str] = mapped_column(
        nullable = False
    )
    country: Mapped[str] = mapped_column(
        nullable = False
    )
    address_type: Mapped[ADDRESS_TYPE]
    is_default: Mapped[bool] = mapped_column(
        default = False
    )
    created_at: Mapped[datetime] = mapped_column(
        default = datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        default = datetime.now,
        onupdate=datetime.now
    )


    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable = False
    )
    
    user: Mapped["User"] = relationship(
        back_populates = "addresses"
    )

    orders:Mapped[list["Order"]]=relationship(
        back_populates="address"
    )





class Category(Base):

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )
    name: Mapped[str] = mapped_column(
        unique = True,
        nullable = False,
        index = True
    )
    description: Mapped[str | None]
    image_url: Mapped[str | None]

    products : Mapped[list["Product"]] = relationship(
        back_populates="category"
    )





class Product(Base):

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        primary_key = True
    )
    name: Mapped[str] = mapped_column(
        unique = True,
        nullable = False,
        index = True
    )
    created_at: Mapped[datetime] = mapped_column(
        default = datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        default = datetime.now,
        onupdate=datetime.now
    )
    description: Mapped[str | None]
    price: Mapped[Decimal] = mapped_column(
    Numeric(10,2),
    nullable=False
    ) 
    stock: Mapped[int] = mapped_column(
        nullable=False,
        default=0
    )
    brand: Mapped[str | None]
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id")
    )

    category: Mapped["Category"]= relationship(
       back_populates="products"
    )

    product_images: Mapped[list["ProductImage"]]=relationship(
        back_populates="product"
    )
    order_items: Mapped[list["OrderItem"]]=relationship(
        back_populates="product"
    )
    cart_items: Mapped[list["CartItem"]] = relationship(
        back_populates="product"
    )
    reviews:Mapped[list["Review"]]=relationship(
        back_populates="product"
    )





class ProductImage(Base):

    __tablename__ = "product_images"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable = False
    )
    image_url: Mapped[str] = mapped_column(
        nullable=False
    )
    is_primary: Mapped[bool]=mapped_column(
        default=False
    )

    product: Mapped["Product"]=relationship(
        back_populates="product_images"
    )
    




class Cart(Base):

    __tablename__ = "cart"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )
    user_id: Mapped[int]=mapped_column(
        ForeignKey("users.id"),
        nullable = False,
        unique = True
    )

    user: Mapped["User"]=relationship(
        back_populates="cart"
    )
    
    cart_items: Mapped[list["CartItem"]]=relationship(
        back_populates="cart",
        cascade="all,delete-orphan"
    )




class CartItem(Base):

    __tablename__ = "cart_items"

    __table_args__ = (
        UniqueConstraint(
          "product_id",
           "cart_id",
           name="uq_cart_product"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key = True
    )
    product_id: Mapped[int]=mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )
    cart_id: Mapped[int]=mapped_column(
        ForeignKey("cart.id"),
        nullable=False
    )
    quantity: Mapped[int] = mapped_column(
        default = 1,
        nullable =  False
    )
    
    product: Mapped["Product"]=relationship(
        back_populates="cart_items"
    )

    cart: Mapped["Cart"]=relationship(
        back_populates="cart_items"
    )



class Order(Base):

    __tablename__ = "orders"

    id: Mapped[int] =mapped_column(
        primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    total_amount: Mapped[Decimal] = mapped_column(
    Numeric(10,2),
    nullable=False
    )
    address_id: Mapped[int]=mapped_column(
        ForeignKey("addresses.id"),
        nullable=False
    )
    status:Mapped[str]
    ordered_at: Mapped[datetime]=mapped_column(
        default=datetime.now
    )
    
    

    user: Mapped["User"]=relationship(
        back_populates="orders"
    )
    address:Mapped["Address"]=relationship(
        back_populates="orders"
    )
    
    order_items: Mapped[list["OrderItem"]]=relationship(
        back_populates="order"
    )



class OrderItem(Base):

    __tablename__ = "order_items"

    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    product_id: Mapped[int]=mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )
    price: Mapped[Decimal] = mapped_column(
    Numeric(10,2),
    nullable=False
    )
    quantity: Mapped[int]=mapped_column(
        default=1,
        nullable=False
    )
    order_id: Mapped[int]=mapped_column(
        ForeignKey("orders.id"),
        nullable=False
    )

    product:Mapped["Product"]=relationship(
        back_populates="order_items"
    )
    order: Mapped["Order"]=relationship(
        back_populates="order_items"
    )
    




class Review(Base):

    __tablename__ = "reviews"

    __table_args__ = (
        CheckConstraint(
            "rating>=1 AND rating<=5",
            name="check_rating"
        ),
        UniqueConstraint(
            "user_id",
            "product_id",
            name="uq_user_product_review"
        )
    )

    id: Mapped[int] =mapped_column(
        primary_key=True
    )
    description:Mapped[str | None]
    rating: Mapped[int]=mapped_column(
        nullable=False
    )
    created_at:Mapped[datetime]=mapped_column(
        default=datetime.now
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    product_id: Mapped[int]=mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )

    user:Mapped["User"]=relationship(
        back_populates="reviews"
    )
    product:Mapped["Product"]=relationship(
        back_populates="reviews"
    )




