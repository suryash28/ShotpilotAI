from sqlalchemy import Column,String, Float, ForeignKey,Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship
from backend.app.database import Base

class ProductVariant(Base):
    __tablename__ = "product_variants"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    variant_name = Column(String, nullable=False)
    sku = Column(String, unique=True, nullable=False)
    price = Column(Float, nullable=False)

    product = relationship(
        "Product",
        back_populates="variants"
    )