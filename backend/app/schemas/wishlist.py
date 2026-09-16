from pydantic import BaseModel


class WishlistCreate(BaseModel):
    product_id: int


class WishlistResponse(BaseModel):
    id: int
    user_id: int
    product_id: int

    class Config:
        from_attributes = True


class WishlistDetailResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    product_name: str
    price: float
    average_rating: float
    review_count: int