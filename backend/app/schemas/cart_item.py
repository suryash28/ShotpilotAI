from pydantic import BaseModel


class CartItemCreate(BaseModel):
    cart_id: int
    product_variant_id: int
    quantity: int


class CartItemUpdate(BaseModel):
    quantity: int


class CartItemResponse(BaseModel):
    id: int
    cart_id: int
    product_variant_id: int
    quantity: int

    class Config:
        from_attributes = True