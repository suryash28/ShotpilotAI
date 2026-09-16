from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.coupon import Coupon
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.product_variant import ProductVariant

from backend.app.schemas.coupon import (
    CouponCreate,
    CouponResponse,
    CouponApplyRequest,
    CouponApplyResponse
)

from backend.app.core.security import (
    require_admin,
    get_current_user
)


router = APIRouter(
    prefix="/coupons",
    tags=["Coupons"]
)


# =========================
# CREATE COUPON
# ADMIN ONLY
# =========================

@router.post(
    "/",
    response_model=CouponResponse
)
def create_coupon(
    coupon_data: CouponCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    code = coupon_data.code.strip().upper()

    # Check duplicate coupon
    existing_coupon = db.query(Coupon).filter(
        Coupon.code == code
    ).first()

    if existing_coupon:
        raise HTTPException(
            status_code=400,
            detail="Coupon code already exists"
        )

    # Expiry validation
    expiry_date = coupon_data.expiry_date

    if expiry_date.tzinfo is None:
        expiry_date = expiry_date.replace(
            tzinfo=timezone.utc
        )

    if expiry_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Expiry date must be in the future"
        )

    # Fixed discount cannot exceed minimum cart value
    if (
        coupon_data.discount_type == "fixed"
        and coupon_data.min_cart_value > 0
        and coupon_data.discount_value > coupon_data.min_cart_value
    ):
        raise HTTPException(
            status_code=400,
            detail="Fixed discount cannot exceed minimum cart value"
        )

    # Create coupon
    new_coupon = Coupon(
        code=code,
        discount_type=coupon_data.discount_type,
        discount_value=coupon_data.discount_value,
        min_cart_value=coupon_data.min_cart_value,
        max_discount=coupon_data.max_discount,
        usage_limit=coupon_data.usage_limit,
        used_count=0,
        expiry_date=expiry_date,
        is_active=coupon_data.is_active
    )

    db.add(new_coupon)
    db.commit()
    db.refresh(new_coupon)

    return new_coupon


# =========================
# GET ALL COUPONS
# ADMIN ONLY
# =========================

@router.get(
    "/",
    response_model=list[CouponResponse]
)
def get_coupons(
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    return db.query(Coupon).order_by(
        Coupon.id.desc()
    ).all()


# =========================
# GET SINGLE COUPON
# ADMIN ONLY
# =========================

@router.get(
    "/{coupon_id}",
    response_model=CouponResponse
)
def get_coupon(
    coupon_id: int,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    coupon = db.query(Coupon).filter(
        Coupon.id == coupon_id
    ).first()

    if not coupon:
        raise HTTPException(
            status_code=404,
            detail="Coupon not found"
        )

    return coupon


# =========================
# UPDATE COUPON
# ADMIN ONLY
# =========================

@router.put(
    "/{coupon_id}",
    response_model=CouponResponse
)
def update_coupon(
    coupon_id: int,
    coupon_data: CouponCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    coupon = db.query(Coupon).filter(
        Coupon.id == coupon_id
    ).first()

    if not coupon:
        raise HTTPException(
            status_code=404,
            detail="Coupon not found"
        )

    code = coupon_data.code.strip().upper()

    # Check duplicate code
    existing_coupon = db.query(Coupon).filter(
        Coupon.code == code,
        Coupon.id != coupon_id
    ).first()

    if existing_coupon:
        raise HTTPException(
            status_code=400,
            detail="Coupon code already exists"
        )

    # Expiry validation
    expiry_date = coupon_data.expiry_date

    if expiry_date.tzinfo is None:
        expiry_date = expiry_date.replace(
            tzinfo=timezone.utc
        )

    if expiry_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Expiry date must be in the future"
        )

    # Fixed discount validation
    if (
        coupon_data.discount_type == "fixed"
        and coupon_data.min_cart_value > 0
        and coupon_data.discount_value > coupon_data.min_cart_value
    ):
        raise HTTPException(
            status_code=400,
            detail="Fixed discount cannot exceed minimum cart value"
        )

    coupon.code = code
    coupon.discount_type = coupon_data.discount_type
    coupon.discount_value = coupon_data.discount_value
    coupon.min_cart_value = coupon_data.min_cart_value
    coupon.max_discount = coupon_data.max_discount
    coupon.usage_limit = coupon_data.usage_limit
    coupon.expiry_date = expiry_date
    coupon.is_active = coupon_data.is_active

    db.commit()
    db.refresh(coupon)

    return coupon


# =========================
# DELETE COUPON
# ADMIN ONLY
# =========================

@router.delete(
    "/{coupon_id}"
)
def delete_coupon(
    coupon_id: int,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    coupon = db.query(Coupon).filter(
        Coupon.id == coupon_id
    ).first()

    if not coupon:
        raise HTTPException(
            status_code=404,
            detail="Coupon not found"
        )

    db.delete(coupon)
    db.commit()

    return {
        "message": "Coupon deleted successfully"
    }
# =========================
# APPLY COUPON
# LOGGED-IN USER
# =========================

@router.post(
    "/apply",
    response_model=CouponApplyResponse
)
def apply_coupon(
    coupon_data: CouponApplyRequest,
    cart_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # =========================
    # FIND CART
    # =========================

    cart = db.query(Cart).filter(
        Cart.id == cart_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    # Customer can only use their own cart
    if (
        current_user.role != "admin"
        and str(cart.customer_id) != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only apply coupons to your own cart"
        )

    # =========================
    # CHECK CART ITEMS
    # =========================

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart_id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    # =========================
    # CALCULATE CART TOTAL
    # =========================

    cart_total = 0.0

    for item in cart_items:

        variant = db.query(ProductVariant).filter(
            ProductVariant.id == item.product_variant_id
        ).first()

        if not variant:
            raise HTTPException(
                status_code=404,
                detail=f"Product variant {item.product_variant_id} not found"
            )

        unit_price = (
            variant.price
            if variant.price is not None
            else variant.product.price
        )

        cart_total += float(unit_price) * item.quantity

    cart_total = round(cart_total, 2)

    # =========================
    # FIND COUPON
    # =========================

    code = coupon_data.code.strip().upper()

    coupon = db.query(Coupon).filter(
        Coupon.code == code
    ).first()

    if not coupon:
        raise HTTPException(
            status_code=404,
            detail="Invalid coupon code"
        )

    # =========================
    # ACTIVE CHECK
    # =========================

    if not coupon.is_active:
        raise HTTPException(
            status_code=400,
            detail="Coupon is inactive"
        )

    # =========================
    # EXPIRY CHECK
    # =========================

    expiry_date = coupon.expiry_date

    if expiry_date.tzinfo is None:
        expiry_date = expiry_date.replace(
            tzinfo=timezone.utc
        )

    if expiry_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Coupon has expired"
        )

    # =========================
    # USAGE LIMIT CHECK
    # =========================

    if (
        coupon.usage_limit is not None
        and coupon.used_count >= coupon.usage_limit
    ):
        raise HTTPException(
            status_code=400,
            detail="Coupon usage limit has been reached"
        )

    # =========================
    # MINIMUM CART VALUE
    # =========================

    if cart_total < coupon.min_cart_value:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Minimum cart value of "
                f"{coupon.min_cart_value} required"
            )
        )

    # =========================
    # CALCULATE DISCOUNT
    # =========================

    if coupon.discount_type == "percentage":

        discount_amount = (
            cart_total * coupon.discount_value
        ) / 100

        # Apply maximum discount limit
        if coupon.max_discount is not None:
            discount_amount = min(
                discount_amount,
                coupon.max_discount
            )

    else:

        # Fixed discount
        discount_amount = coupon.discount_value

    # Discount cannot exceed cart total
    discount_amount = min(
        discount_amount,
        cart_total
    )

    discount_amount = round(
        discount_amount,
        2
    )

    final_amount = round(
        cart_total - discount_amount,
        2
    )

    return CouponApplyResponse(
        coupon_code=coupon.code,
        cart_total=cart_total,
        discount_amount=discount_amount,
        final_amount=final_amount,
        message="Coupon applied successfully"
    )