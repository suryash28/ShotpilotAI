from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from backend.app.database import Base


class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, index=True)

    code = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    discount_type = Column(
        String,
        nullable=False
    )
    # percentage / fixed

    discount_value = Column(
        Float,
        nullable=False
    )

    min_cart_value = Column(
        Float,
        default=0,
        nullable=False
    )

    max_discount = Column(
        Float,
        nullable=True
    )

    usage_limit = Column(
        Integer,
        nullable=True
    )

    used_count = Column(
        Integer,
        default=0,
        nullable=False
    )

    expiry_date = Column(
        DateTime,
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )