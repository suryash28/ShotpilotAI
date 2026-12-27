from pydantic import BaseModel


class CartCreate(BaseModel):
    customer_id: str


class CartResponse(BaseModel):
    id: int
    customer_id: str
    status: str

    class Config:
        from_attributes = True


class CartItemDetail(BaseModel):
    cart_item_id: int
    product_id: int
    product_variant_id: int
    product_name: str
    category: str | None = None
    image_url: str | None = None
    variant_name: str
    sku: str
    price: float
    quantity: int
    total_price: float


class CartDetailResponse(BaseModel):
    cart_id: int
    customer_id: str
    status: str
    items: list[CartItemDetail]
    cart_total: float
