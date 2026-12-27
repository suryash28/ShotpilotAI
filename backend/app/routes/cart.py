from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.product_variant import ProductVariant
from backend.app.models.product import Product
from backend.app.models.user import User

from backend.app.schemas.cart import (
    CartCreate,
    CartResponse,
    CartDetailResponse,
    CartItemDetail
)

from backend.app.core.security import get_current_user


router = APIRouter(
    prefix="/carts",
    tags=["Carts"]
)


# =========================
# CREATE CART
# =========================

@router.post("/", response_model=CartResponse)
def create_cart(
    cart: CartCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    customer_id = str(current_user.id)

    existing_cart = db.query(Cart).filter(
        Cart.customer_id == customer_id,
        Cart.status == "active"
    ).first()

    if existing_cart:
        raise HTTPException(
            status_code=400,
            detail="Active cart already exists for this customer"
        )

    new_cart = Cart(
        customer_id=customer_id
    )

    db.add(new_cart)
    db.commit()
    db.refresh(new_cart)

    return new_cart


# =========================
# GET CARTS
# =========================

@router.get("/", response_model=list[CartResponse])
def get_carts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Admin can see all carts
    if current_user.role == "admin":
        carts = db.query(Cart).all()

    # Customer can see only own carts
    else:
        carts = db.query(Cart).filter(
            Cart.customer_id == str(current_user.id)
        ).all()

    return carts


# =========================
# GET SINGLE CART
# =========================

@router.get("/{cart_id}", response_model=CartResponse)
def get_cart(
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

    # Customer can only access own cart
    if (
        current_user.role != "admin"
        and cart.customer_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only access your own cart"
        )

    return cart


# =========================
# GET CART DETAILS
# =========================

@router.get(
    "/{cart_id}/details",
    response_model=CartDetailResponse
)
def get_cart_details(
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

    # Customer can only access own cart
    if (
        current_user.role != "admin"
        and cart.customer_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only access your own cart"
        )

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart_id
    ).all()

    items = []
    cart_total = 0

    for cart_item in cart_items:

        variant = db.query(ProductVariant).filter(
            ProductVariant.id == cart_item.product_variant_id
        ).first()

        if not variant:
            raise HTTPException(
                status_code=404,
                detail="Product variant not found"
            )

        product = db.query(Product).filter(
            Product.id == variant.product_id
        ).first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        total_price = (
            float(variant.price) *
            cart_item.quantity
        )

        items.append(
            CartItemDetail(
                cart_item_id=cart_item.id,
                product_id=product.id,
                product_variant_id=variant.id,
                product_name=product.name,
                category=product.category.name if product.category else None,
                image_url=product.image_url,
                variant_name=variant.variant_name,
                sku=variant.sku,
                price=float(variant.price),
                quantity=cart_item.quantity,
                total_price=total_price
            )
        )

        cart_total += total_price

    return CartDetailResponse(
        cart_id=cart.id,
        customer_id=cart.customer_id,
        status=cart.status,
        items=items,
        cart_total=cart_total
    )
