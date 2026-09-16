from pydantic import BaseModel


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
    status: str

    items: list[OrderItemResponse]

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str