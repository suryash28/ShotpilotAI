from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Inventory(Base):
    __tablename__ = "inventory"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    product_variant_id: Mapped[int] = mapped_column(
        ForeignKey("product_variants.id"),
        unique=True,
        nullable=False
    )

    available_stock: Mapped[int] = mapped_column(
        default=0,
        nullable=False
    )

    reserved_stock: Mapped[int] = mapped_column(
        default=0,
        nullable=False
    )