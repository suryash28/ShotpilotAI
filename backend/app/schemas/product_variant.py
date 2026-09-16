from pydantic import BaseModel


class ProductVariantCreate(BaseModel):
    product_id: int
    variant_name: str
    sku: str
    price: float


class ProductVariantResponse(BaseModel):
    id: int
    product_id: int
    variant_name: str
    sku: str
    price: float

    class Config:
        from_attributes = True