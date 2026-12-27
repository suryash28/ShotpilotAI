
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship

from backend.app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    cart_id = Column(Integer, unique=True, nullable=False)
    customer_id = Column(String, nullable=False)

    # Order amount
    subtotal = Column(Float, nullable=False, default=0)
    discount_amount = Column(Float, nullable=False, default=0)
    coupon_code = Column(String, nullable=True)
    total_amount = Column(Float, nullable=False)

    # Shipping address snapshot
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    address_line = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    postal_code = Column(String, nullable=False)
    country = Column(String, nullable=False, default="India")

    # Payment details
    payment_method = Column(String, nullable=False, default="cod")
    payment_status = Column(String, nullable=False, default="pending")
    payment_reference = Column(String, nullable=True)

    status = Column(String, default="confirmed", nullable=False)

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )
