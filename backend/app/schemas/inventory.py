from pydantic import BaseModel


class InventoryCreate(BaseModel):
    product_variant_id: int
    available_stock: int
    reserved_stock: int = 0


class InventoryResponse(BaseModel):
    id: int
    product_variant_id: int
    available_stock: int
    reserved_stock: int

class InventoryUpdate(BaseModel):
    available_stock: int
    reserved_stock: int      

    class Config:
        from_attributes = True

      