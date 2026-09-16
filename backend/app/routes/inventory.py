from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.inventory import Inventory
from backend.app.models.product_variant import ProductVariant
from backend.app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse
)
from backend.app.core.security import require_admin


router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)


# =========================
# CREATE INVENTORY - ADMIN
# =========================

@router.post(
    "/",
    response_model=InventoryResponse
)
def create_inventory(
    inventory: InventoryCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    if inventory.available_stock < 0:
        raise HTTPException(
            status_code=400,
            detail="Available stock cannot be negative"
        )

    if inventory.reserved_stock < 0:
        raise HTTPException(
            status_code=400,
            detail="Reserved stock cannot be negative"
        )

    variant = db.query(ProductVariant).filter(
        ProductVariant.id == inventory.product_variant_id
    ).first()

    if not variant:
        raise HTTPException(
            status_code=404,
            detail="Product variant not found"
        )

    existing_inventory = db.query(Inventory).filter(
        Inventory.product_variant_id == inventory.product_variant_id
    ).first()

    if existing_inventory:
        raise HTTPException(
            status_code=400,
            detail="Inventory already exists for this variant"
        )

    new_inventory = Inventory(
        product_variant_id=inventory.product_variant_id,
        available_stock=inventory.available_stock,
        reserved_stock=inventory.reserved_stock
    )

    db.add(new_inventory)
    db.commit()
    db.refresh(new_inventory)

    return new_inventory


# =========================
# UPDATE INVENTORY - ADMIN
# =========================

@router.put(
    "/{inventory_id}",
    response_model=InventoryResponse
)
def update_inventory(
    inventory_id: int,
    inventory_data: InventoryUpdate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    inventory = db.query(Inventory).filter(
        Inventory.id == inventory_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    if inventory_data.available_stock < 0:
        raise HTTPException(
            status_code=400,
            detail="Available stock cannot be negative"
        )

    if inventory_data.reserved_stock < 0:
        raise HTTPException(
            status_code=400,
            detail="Reserved stock cannot be negative"
        )

    inventory.available_stock = inventory_data.available_stock
    inventory.reserved_stock = inventory_data.reserved_stock

    db.commit()
    db.refresh(inventory)

    return inventory


# =========================
# GET INVENTORY
# =========================

@router.get(
    "/",
    response_model=list[InventoryResponse]
)
def get_inventory(
    db: Session = Depends(get_db)
):
    return db.query(Inventory).all()