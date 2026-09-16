from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.product_variant import ProductVariant
from backend.app.models.inventory import Inventory
from backend.app.models.user import User
from backend.app.schemas.cart_item import (
    CartItemCreate,
    CartItemUpdate,
    CartItemResponse
)
from backend.app.core.security import get_current_user


router = APIRouter(
    prefix="/cart-items",
    tags=["Cart Items"]
)


# =========================
# ADD ITEM TO CART
# =========================

@router.post(
    "/",
    response_model=CartItemResponse
)
def add_to_cart(
    item: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if item.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0"
        )

    cart = db.query(Cart).filter(
        Cart.id == item.cart_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    # Customer can modify only their own cart
    if (
        current_user.role != "admin"
        and cart.customer_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only modify your own cart"
        )

    if cart.status != "active":
        raise HTTPException(
            status_code=400,
            detail="Cart is not active"
        )

    variant = db.query(ProductVariant).filter(
        ProductVariant.id == item.product_variant_id
    ).first()

    if not variant:
        raise HTTPException(
            status_code=404,
            detail="Product variant not found"
        )

    inventory = db.query(Inventory).filter(
        Inventory.product_variant_id == item.product_variant_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    if inventory.available_stock < item.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == item.cart_id,
        CartItem.product_variant_id == item.product_variant_id
    ).first()

    if existing_item:
        existing_item.quantity += item.quantity

        inventory.available_stock -= item.quantity
        inventory.reserved_stock += item.quantity

        db.commit()
        db.refresh(existing_item)

        return existing_item

    new_item = CartItem(
        cart_id=item.cart_id,
        product_variant_id=item.product_variant_id,
        quantity=item.quantity
    )

    inventory.available_stock -= item.quantity
    inventory.reserved_stock += item.quantity

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return new_item


# =========================
# GET CART ITEMS
# =========================

@router.get(
    "/cart/{cart_id}",
    response_model=list[CartItemResponse]
)
def get_cart_items(
    cart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart = db.query(Cart).filter(
        Cart.id == cart_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    if (
        current_user.role != "admin"
        and cart.customer_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only access your own cart"
        )

    return db.query(CartItem).filter(
        CartItem.cart_id == cart_id
    ).all()


# =========================
# UPDATE CART ITEM
# =========================

@router.put(
    "/{cart_item_id}",
    response_model=CartItemResponse
)
def update_cart_item(
    cart_item_id: int,
    item: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if item.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.id == cart_item_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    cart = db.query(Cart).filter(
        Cart.id == cart_item.cart_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    if (
        current_user.role != "admin"
        and cart.customer_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only modify your own cart"
        )

    if cart.status != "active":
        raise HTTPException(
            status_code=400,
            detail="Cart is not active"
        )

    inventory = db.query(Inventory).filter(
        Inventory.product_variant_id == cart_item.product_variant_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    quantity_difference = item.quantity - cart_item.quantity

    if quantity_difference > 0:

        if inventory.available_stock < quantity_difference:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock"
            )

        inventory.available_stock -= quantity_difference
        inventory.reserved_stock += quantity_difference

    elif quantity_difference < 0:

        quantity_to_restore = abs(quantity_difference)

        inventory.available_stock += quantity_to_restore
        inventory.reserved_stock -= quantity_to_restore

        if inventory.reserved_stock < 0:
            inventory.reserved_stock = 0

    cart_item.quantity = item.quantity

    db.commit()
    db.refresh(cart_item)

    return cart_item


# =========================
# REMOVE CART ITEM
# =========================

@router.delete("/{cart_item_id}")
def remove_cart_item(
    cart_item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_item = db.query(CartItem).filter(
        CartItem.id == cart_item_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    cart = db.query(Cart).filter(
        Cart.id == cart_item.cart_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    if (
        current_user.role != "admin"
        and cart.customer_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only modify your own cart"
        )

    if cart.status != "active":
        raise HTTPException(
            status_code=400,
            detail="Cart is not active"
        )

    inventory = db.query(Inventory).filter(
        Inventory.product_variant_id == cart_item.product_variant_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    inventory.available_stock += cart_item.quantity
    inventory.reserved_stock -= cart_item.quantity

    if inventory.reserved_stock < 0:
        inventory.reserved_stock = 0

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Item removed from cart successfully"
    }