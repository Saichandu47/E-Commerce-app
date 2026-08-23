from pydantic import BaseModel,ConfigDict
from pydantic import EmailStr,Field
from datetime import datetime
from enum import Enum
from app.models import UserRole,ADDRESS_TYPE
from decimal import Decimal



class Register(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    profile_image: str | None = None



class Login(BaseModel):
    email: EmailStr
    password: str



class RegisterResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)



class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"



class RefreshToken(BaseModel):
    refresh_token: str


class ForgotPassword(BaseModel):
    email: EmailStr


class ResetPassword(BaseModel):
    token: str
    new_password: str



class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    phone: str
    role: UserRole
    is_verified: bool
    profile_image: str | None = None
    created_at: datetime
    updated_at: datetime




class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    profile_image: str | None = None





class AddressCreate(BaseModel):
    pincode: str
    landmark: str | None = None
    street: str
    city: str
    state: str
    country: str
    address_type: ADDRESS_TYPE
    is_default: bool = False




class AddressUpdate(BaseModel):
    pincode: str | None = None
    landmark: str | None = None
    street: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    address_type: ADDRESS_TYPE | None = None
    is_default: bool | None = None




class AddressResponse(BaseModel):
    id: int
    pincode: str
    landmark: str | None
    street: str
    city: str
    state: str
    country: str
    address_type: ADDRESS_TYPE
    is_default: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )





class CategoryCreate(BaseModel):
    name: str
    description: str | None = None
    image_url: str | None = None



class CategoryUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    image_url: str | None = None



class CategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None
    image_url: str | None

    model_config = ConfigDict(
        from_attributes=True
    )






class ProductCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        max_length=5000
    )

    price: Decimal = Field(
        gt=0
    )

    stock: int = Field(
        ge=0
    )

    brand: str | None = Field(
        default=None,
        max_length=100
    )

    category_id: int



class ProductUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        max_length=5000
    )

    price: Decimal | None = Field(
        default=None,
        gt=0
    )

    stock: int | None = Field(
        default=None,
        ge=0
    )

    brand: str | None = Field(
        default=None,
        max_length=100
    )

    category_id: int | None = None






class ProductResponse(BaseModel):
    id: int
    name: str
    description: str | None
    price: Decimal
    stock: int
    brand: str | None
    category_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )




class ProductImageCreate(BaseModel):
    image_url: str
    is_primary: bool = False
 



class ProductImageResponse(BaseModel):
    id: int
    image_url: str
    is_primary: bool
    product_id: int

    model_config = ConfigDict(
        from_attributes=True
    )



class ProductImageUpdate(BaseModel):
    image_url: str | None = None
    is_primary: bool | None = None





class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(
        default=1,
        ge=1
    )




class CartItemUpdate(BaseModel):
    quantity: int = Field(
        ge=1
    )





class CartItemResponse(BaseModel):
    id: int
    quantity: int
    product: ProductResponse

    model_config = ConfigDict(
        from_attributes=True
    )




class CartResponse(BaseModel):
    id: int
    user_id: int
    cart_items: list[CartItemResponse]

    model_config = ConfigDict(
        from_attributes=True
    )



class OrderCreate(BaseModel):
    address_id: int





class OrderItemResponse(BaseModel):
    quantity: int
    price: Decimal
    product: ProductResponse

    model_config = ConfigDict(from_attributes=True)



class OrderResponse(BaseModel):
    id: int
    total_amount: Decimal
    status: str
    ordered_at: datetime
    order_items: list[OrderItemResponse]
    user_id: int
    address_id: int

    model_config = ConfigDict(from_attributes=True)



class OrderStatusUpdate(BaseModel):
    status: str




class ReviewCreate(BaseModel):
    rating: int = Field(
        ge=1,
        le=5
    )

    description: str | None = Field(
        default=None,
        max_length=1000
    )




class ReviewUpdate(BaseModel):
    rating: int | None = Field(
        default=None,
        ge=1,
        le=5
    )

    description: str | None = Field(
        default=None,
        max_length=1000
    )





class ReviewResponse(BaseModel):
    id: int
    rating: int
    description: str | None
    created_at: datetime
    user_id: int
    product_id: int

    model_config = ConfigDict(
        from_attributes=True
    )




class UpdateRole(BaseModel):
    role: UserRole | None = None
