from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class CouponCreate(BaseModel):
    code: str = Field(..., min_length=3, max_length=50)

    discount_type: str

    discount_value: float = Field(..., gt=0)

    min_cart_value: float = Field(
        default=0,
        ge=0
    )

    max_discount: float | None = Field(
        default=None,
        gt=0
    )

    usage_limit: int | None = Field(
        default=None,
        gt=0
    )

    expiry_date: datetime

    is_active: bool = True

    @field_validator("code")
    @classmethod
    def validate_code(cls, value):
        value = value.strip().upper()

        if not value:
            raise ValueError("Coupon code cannot be empty")

        return value

    @field_validator("discount_type")
    @classmethod
    def validate_discount_type(cls, value):
        value = value.strip().lower()

        if value not in ["percentage", "fixed"]:
            raise ValueError(
                "discount_type must be percentage or fixed"
            )

        return value

    @field_validator("discount_value")
    @classmethod
    def validate_discount_value(cls, value, info):
        discount_type = info.data.get("discount_type")

        if discount_type == "percentage" and value > 100:
            raise ValueError(
                "Percentage discount cannot exceed 100"
            )

        return value


class CouponResponse(BaseModel):
    id: int
    code: str
    discount_type: str
    discount_value: float
    min_cart_value: float
    max_discount: float | None
    usage_limit: int | None
    used_count: int
    expiry_date: datetime
    is_active: bool

    class Config:
        from_attributes = True


class CouponApplyRequest(BaseModel):
    code: str = Field(..., min_length=3, max_length=50)


class CouponApplyResponse(BaseModel):
    coupon_code: str
    cart_total: float
    discount_amount: float
    final_amount: float
    message: str