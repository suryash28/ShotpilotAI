from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.product import Product
from backend.app.models.product_variant import ProductVariant
from backend.app.schemas.product_variant import (
    ProductVariantCreate,
    ProductVariantResponse
)
from backend.app.core.security import require_admin


router = APIRouter(
    prefix="/product-variants",
    tags=["Product Variants"]
)


# =========================
# CREATE VARIANT - ADMIN
# =========================

@router.post(
    "/",
    response_model=ProductVariantResponse
)
def create_product_variant(
    variant: ProductVariantCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    if not variant.variant_name or not variant.variant_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Variant name cannot be empty"
        )

    if not variant.sku or not variant.sku.strip():
        raise HTTPException(
            status_code=400,
            detail="SKU cannot be empty"
        )

    if variant.price < 0:
        raise HTTPException(
            status_code=400,
            detail="Variant price cannot be negative"
        )

    product = db.query(Product).filter(
        Product.id == variant.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    existing_sku = db.query(ProductVariant).filter(
        ProductVariant.sku == variant.sku.strip()
    ).first()

    if existing_sku:
        raise HTTPException(
            status_code=400,
            detail="SKU already exists"
        )

    new_variant = ProductVariant(
        product_id=variant.product_id,
        variant_name=variant.variant_name.strip(),
        sku=variant.sku.strip(),
        price=variant.price
    )

    db.add(new_variant)
    db.commit()
    db.refresh(new_variant)

    return new_variant


# =========================
# GET ALL VARIANTS
# =========================

@router.get(
    "/",
    response_model=list[ProductVariantResponse]
)
def get_product_variants(
    db: Session = Depends(get_db)
):
    return db.query(ProductVariant).all()


# =========================
# GET VARIANTS BY PRODUCT
# =========================

@router.get(
    "/product/{product_id}",
    response_model=list[ProductVariantResponse]
)
def get_variants_by_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return db.query(ProductVariant).filter(
        ProductVariant.product_id == product_id
    ).all()