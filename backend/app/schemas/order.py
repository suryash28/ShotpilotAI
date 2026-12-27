
from typing import Literal
from pydantic import BaseModel, Field


class CheckoutRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=15)
    address_line: str = Field(min_length=5, max_length=500)
    city: str
    state: str
    postal_code: str = Field(min_length=6, max_length=10)
    country: str = "India"

    payment_method: Literal["cod", "online"] = "cod"
    coupon_code: str | None = None


class OrderItemResponse(BaseModel):
    id: int
    product_variant_id: int
    quantity: int
    price: float
    total_price: float

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    cart_id: int
    customer_id: str

    subtotal: float
    discount_amount: float
    coupon_code: str | None
    total_amount: float

    # Shipping address
    full_name: str
    phone: str
    address_line: str
    city: str
    state: str
    postal_code: str
    country: str

    # Payment details
    payment_method: str
    payment_status: str
    payment_reference: str | None

    status: str
    items: list[OrderItemResponse]

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str
