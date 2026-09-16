from sqlalchemy import Column, Integer, String, Float
from backend.app.database import Base
from sqlalchemy.orm import relationship


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    cart_id = Column(
        Integer,
        unique=True,
        nullable=False
    )

    customer_id = Column(
        String,
        nullable=False
    )

    # Original cart amount before discount
    subtotal = Column(
        Float,
        nullable=False,
        default=0
    )

    # Coupon discount
    discount_amount = Column(
        Float,
        nullable=False,
        default=0
    )

    # Coupon code used for this order
    coupon_code = Column(
        String,
        nullable=True
    )

    # Final amount after discount
    total_amount = Column(
        Float,
        nullable=False
    )

    status = Column(
        String,
        default="confirmed"
    )

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )