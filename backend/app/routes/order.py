from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db

from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.product_variant import ProductVariant
from backend.app.models.inventory import Inventory
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.user import User
from backend.app.models.coupon import Coupon

from backend.app.schemas.order import (
    OrderResponse,
    OrderItemResponse,
    OrderStatusUpdate
)

from backend.app.core.security import (
    get_current_user,
    require_admin
)


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# =========================================================
# CHECKOUT - LOGGED IN USER
# =========================================================

@router.post(
    "/checkout/{cart_id}",
    response_model=OrderResponse
)
def checkout(
    cart_id: int,
    coupon_code: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # =====================================================
    # FIND CART
    # =====================================================

    cart = db.query(Cart).filter(
        Cart.id == cart_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    # =====================================================
    # CHECK CART OWNERSHIP
    # =====================================================

    if str(cart.customer_id) != str(current_user.id):
        raise HTTPException(
            status_code=403,
            detail="You can only checkout your own cart"
        )

    # =====================================================
    # CHECK CART STATUS
    # =====================================================

    if cart.status != "active":
        raise HTTPException(
            status_code=400,
            detail="Cart is not active"
        )

    # =====================================================
    # GET CART ITEMS
    # =====================================================

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart_id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    # =====================================================
    # CALCULATE SUBTOTAL
    # =====================================================

    subtotal = 0.0

    for cart_item in cart_items:

        variant = db.query(ProductVariant).filter(
            ProductVariant.id == cart_item.product_variant_id
        ).first()

        if not variant:
            raise HTTPException(
                status_code=404,
                detail="Product variant not found"
            )

        inventory = db.query(Inventory).filter(
            Inventory.product_variant_id == variant.id
        ).first()

        if not inventory:
            raise HTTPException(
                status_code=404,
                detail="Inventory not found"
            )

        price = float(variant.price)

        total_price = price * cart_item.quantity

        subtotal += total_price

    subtotal = round(subtotal, 2)

    # =====================================================
    # COUPON VALIDATION
    # =====================================================

    discount_amount = 0.0
    applied_coupon = None

    if coupon_code:

        code = coupon_code.strip().upper()

        # -------------------------------------------------
        # FIND COUPON
        # -------------------------------------------------

        applied_coupon = db.query(Coupon).filter(
            Coupon.code == code
        ).first()

        if not applied_coupon:
            raise HTTPException(
                status_code=404,
                detail="Invalid coupon code"
            )

        # -------------------------------------------------
        # ACTIVE CHECK
        # -------------------------------------------------

        if not applied_coupon.is_active:
            raise HTTPException(
                status_code=400,
                detail="Coupon is inactive"
            )

        # -------------------------------------------------
        # EXPIRY CHECK
        # -------------------------------------------------

        expiry_date = applied_coupon.expiry_date

        if expiry_date.tzinfo is None:
            expiry_date = expiry_date.replace(
                tzinfo=timezone.utc
            )

        if expiry_date <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=400,
                detail="Coupon has expired"
            )

        # -------------------------------------------------
        # USAGE LIMIT CHECK
        # -------------------------------------------------

        if (
            applied_coupon.usage_limit is not None
            and applied_coupon.used_count >= applied_coupon.usage_limit
        ):
            raise HTTPException(
                status_code=400,
                detail="Coupon usage limit has been reached"
            )

        # -------------------------------------------------
        # MINIMUM CART VALUE CHECK
        # -------------------------------------------------

        if subtotal < applied_coupon.min_cart_value:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Minimum cart value of "
                    f"{applied_coupon.min_cart_value} required"
                )
            )

        # -------------------------------------------------
        # CALCULATE DISCOUNT
        # -------------------------------------------------

        if applied_coupon.discount_type == "percentage":

            discount_amount = (
                subtotal *
                applied_coupon.discount_value
            ) / 100

            # Maximum discount cap
            if applied_coupon.max_discount is not None:

                discount_amount = min(
                    discount_amount,
                    applied_coupon.max_discount
                )

        elif applied_coupon.discount_type == "fixed":

            discount_amount = (
                applied_coupon.discount_value
            )

        else:

            raise HTTPException(
                status_code=400,
                detail="Invalid coupon discount type"
            )

        # -------------------------------------------------
        # DISCOUNT CANNOT EXCEED SUBTOTAL
        # -------------------------------------------------

        discount_amount = min(
            discount_amount,
            subtotal
        )

        discount_amount = round(
            discount_amount,
            2
        )

    # =====================================================
    # FINAL AMOUNT
    # =====================================================

    total_amount = round(
        subtotal - discount_amount,
        2
    )

    # =====================================================
    # CREATE ORDER
    # =====================================================

    order = Order(
        cart_id=cart.id,
        customer_id=cart.customer_id,

        subtotal=subtotal,

        discount_amount=discount_amount,

        coupon_code=(
            applied_coupon.code
            if applied_coupon
            else None
        ),

        total_amount=total_amount,

        status="confirmed"
    )

    db.add(order)

    db.flush()

    # =====================================================
    # CREATE ORDER ITEMS
    # =====================================================

    order_items_response = []

    for cart_item in cart_items:

        variant = db.query(ProductVariant).filter(
            ProductVariant.id == cart_item.product_variant_id
        ).first()

        if not variant:
            raise HTTPException(
                status_code=404,
                detail="Product variant not found"
            )

        inventory = db.query(Inventory).filter(
            Inventory.product_variant_id == variant.id
        ).first()

        if not inventory:
            raise HTTPException(
                status_code=404,
                detail="Inventory not found"
            )

        price = float(variant.price)

        total_price = (
            price *
            cart_item.quantity
        )

        # -------------------------------------------------
        # ORDER ITEM
        # -------------------------------------------------

        order_item = OrderItem(
            order_id=order.id,
            product_variant_id=variant.id,
            quantity=cart_item.quantity,
            price=price,
            total_price=total_price
        )

        db.add(order_item)

        # -------------------------------------------------
        # RELEASE RESERVED STOCK
        # -------------------------------------------------

        inventory.reserved_stock -= (
            cart_item.quantity
        )

        if inventory.reserved_stock < 0:
            inventory.reserved_stock = 0

        order_items_response.append(
            OrderItemResponse(
                id=0,
                product_variant_id=variant.id,
                quantity=cart_item.quantity,
                price=price,
                total_price=total_price
            )
        )

    # =====================================================
    # INCREMENT COUPON USAGE
    # =====================================================

    if applied_coupon:

        applied_coupon.used_count += 1

    # =====================================================
    # MARK CART AS CHECKED OUT
    # =====================================================

    cart.status = "checked_out"

    # =====================================================
    # COMMIT TRANSACTION
    # =====================================================

    db.commit()

    db.refresh(order)

    # =====================================================
    # ASSIGN RESPONSE ITEM IDS
    # =====================================================

    for index, order_item in enumerate(
        order_items_response,
        start=1
    ):
        order_item.id = index

    # =====================================================
    # RETURN ORDER
    # =====================================================

    return OrderResponse(
        id=order.id,
        cart_id=order.cart_id,
        customer_id=order.customer_id,

        subtotal=order.subtotal,

        discount_amount=order.discount_amount,

        coupon_code=order.coupon_code,

        total_amount=order.total_amount,

        status=order.status,

        items=order_items_response
    )


# =========================================================
# GET SINGLE ORDER
# =========================================================

@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    # Customer can only access own order
    if (
        current_user.role != "admin"
        and str(order.customer_id) != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only access your own order"
        )

    order_items = db.query(OrderItem).filter(
        OrderItem.order_id == order_id
    ).all()

    items = []

    for item in order_items:

        items.append(
            OrderItemResponse(
                id=item.id,
                product_variant_id=item.product_variant_id,
                quantity=item.quantity,
                price=item.price,
                total_price=item.total_price
            )
        )

    return OrderResponse(
        id=order.id,
        cart_id=order.cart_id,
        customer_id=order.customer_id,

        subtotal=order.subtotal,

        discount_amount=order.discount_amount,

        coupon_code=order.coupon_code,

        total_amount=order.total_amount,

        status=order.status,

        items=items
    )


# =========================================================
# GET ALL ORDERS
# =========================================================

@router.get(
    "/",
    response_model=list[OrderResponse]
)
def get_all_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # Admin can see all orders
    if current_user.role == "admin":

        orders = db.query(Order).all()

    # Customer can see only own orders
    else:

        orders = db.query(Order).filter(
            Order.customer_id == str(current_user.id)
        ).all()

    result = []

    for order in orders:

        order_items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()

        items = []

        for item in order_items:

            items.append(
                OrderItemResponse(
                    id=item.id,
                    product_variant_id=item.product_variant_id,
                    quantity=item.quantity,
                    price=item.price,
                    total_price=item.total_price
                )
            )

        result.append(
            OrderResponse(
                id=order.id,
                cart_id=order.cart_id,
                customer_id=order.customer_id,

                subtotal=order.subtotal,

                discount_amount=order.discount_amount,

                coupon_code=order.coupon_code,

                total_amount=order.total_amount,

                status=order.status,

                items=items
            )
        )

    return result


# =========================================================
# UPDATE ORDER STATUS - ADMIN
# =========================================================

@router.put(
    "/{order_id}/status",
    response_model=OrderResponse
)
def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    valid_statuses = [
        "confirmed",
        "processing",
        "shipped",
        "delivered",
        "cancelled"
    ]

    # =====================================================
    # VALID STATUS
    # =====================================================

    if status_data.status not in valid_statuses:

        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    # =====================================================
    # FIND ORDER
    # =====================================================

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    # =====================================================
    # ALLOWED TRANSITIONS
    # =====================================================

    allowed_transitions = {

        "confirmed": [
            "processing",
            "cancelled"
        ],

        "processing": [
            "shipped",
            "cancelled"
        ],

        "shipped": [
            "delivered"
        ],

        "delivered": [],

        "cancelled": []
    }

    # =====================================================
    # PREVENT INVALID UPDATES
    # =====================================================

    if order.status == "cancelled":

        raise HTTPException(
            status_code=400,
            detail="Cancelled order cannot be updated"
        )

    if order.status == "delivered":

        raise HTTPException(
            status_code=400,
            detail="Delivered order cannot be updated"
        )

    if status_data.status not in allowed_transitions.get(
        order.status,
        []
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                f"Cannot change order status from "
                f"{order.status} to "
                f"{status_data.status}"
            )
        )

    # =====================================================
    # CANCEL ORDER
    # =====================================================

    if status_data.status == "cancelled":

        order_items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()

        for item in order_items:

            inventory = db.query(Inventory).filter(
                Inventory.product_variant_id ==
                item.product_variant_id
            ).first()

            if not inventory:

                raise HTTPException(
                    status_code=404,
                    detail="Inventory not found"
                )

            inventory.available_stock += (
                item.quantity
            )

        order.status = "cancelled"

    else:

        order.status = status_data.status

    # =====================================================
    # SAVE
    # =====================================================

    db.commit()

    db.refresh(order)

    # =====================================================
    # GET ORDER ITEMS
    # =====================================================

    order_items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    items = []

    for item in order_items:

        items.append(
            OrderItemResponse(
                id=item.id,
                product_variant_id=item.product_variant_id,
                quantity=item.quantity,
                price=item.price,
                total_price=item.total_price
            )
        )

    # =====================================================
    # RESPONSE
    # =====================================================

    return OrderResponse(
        id=order.id,
        cart_id=order.cart_id,
        customer_id=order.customer_id,

        subtotal=order.subtotal,

        discount_amount=order.discount_amount,

        coupon_code=order.coupon_code,

        total_amount=order.total_amount,

        status=order.status,

        items=items
    )