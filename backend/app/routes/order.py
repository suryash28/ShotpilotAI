
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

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
    CheckoutRequest,
    OrderResponse,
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
# CHECKOUT
# =========================================================

@router.post(
    "/checkout/{cart_id}",
    response_model=OrderResponse
)
def checkout(
    cart_id: int,
    checkout_data: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        # Online payment is not enabled until gateway integration.
        if checkout_data.payment_method != "cod":
            raise HTTPException(
                status_code=400,
                detail="Online payment is not available yet. Please select COD."
            )

        # Find cart
        cart = db.query(Cart).filter(
            Cart.id == cart_id
        ).first()

        if not cart:
            raise HTTPException(
                status_code=404,
                detail="Cart not found"
            )

        # Ownership
        if str(cart.customer_id) != str(current_user.id):
            raise HTTPException(
                status_code=403,
                detail="You can only checkout your own cart"
            )

        # Cart status
        if cart.status != "active":
            raise HTTPException(
                status_code=400,
                detail="Cart is not active"
            )

        # Cart items
        cart_items = db.query(CartItem).filter(
            CartItem.cart_id == cart_id
        ).all()

        if not cart_items:
            raise HTTPException(
                status_code=400,
                detail="Cart is empty"
            )

        # Calculate subtotal and validate inventory
        subtotal = 0.0
        item_details = []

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

            if inventory.reserved_stock < cart_item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail="Reserved inventory is insufficient"
                )

            price = float(variant.price)
            total_price = round(price * cart_item.quantity, 2)

            subtotal += total_price

            item_details.append({
                "variant_id": variant.id,
                "quantity": cart_item.quantity,
                "price": price,
                "total_price": total_price,
                "inventory": inventory
            })

        subtotal = round(subtotal, 2)

        # Coupon validation
        discount_amount = 0.0
        applied_coupon = None

        if checkout_data.coupon_code:

            code = checkout_data.coupon_code.strip().upper()

            applied_coupon = db.query(Coupon).filter(
                Coupon.code == code
            ).first()

            if not applied_coupon:
                raise HTTPException(
                    status_code=404,
                    detail="Invalid coupon code"
                )

            if not applied_coupon.is_active:
                raise HTTPException(
                    status_code=400,
                    detail="Coupon is inactive"
                )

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

            if (
                applied_coupon.usage_limit is not None
                and applied_coupon.used_count >= applied_coupon.usage_limit
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Coupon usage limit has been reached"
                )

            if subtotal < applied_coupon.min_cart_value:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Minimum cart value of "
                        f"{applied_coupon.min_cart_value} required"
                    )
                )

            if applied_coupon.discount_type == "percentage":

                discount_amount = (
                    subtotal * applied_coupon.discount_value
                ) / 100

                if applied_coupon.max_discount is not None:
                    discount_amount = min(
                        discount_amount,
                        applied_coupon.max_discount
                    )

            elif applied_coupon.discount_type == "fixed":

                discount_amount = applied_coupon.discount_value

            else:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid coupon discount type"
                )

            discount_amount = round(
                min(discount_amount, subtotal),
                2
            )

        total_amount = round(
            subtotal - discount_amount,
            2
        )

        # Create order
        order = Order(
            cart_id=cart.id,
            customer_id=str(current_user.id),

            subtotal=subtotal,
            discount_amount=discount_amount,

            coupon_code=(
                applied_coupon.code
                if applied_coupon else None
            ),

            total_amount=total_amount,

            # Shipping address snapshot
            full_name=checkout_data.full_name.strip(),
            phone=checkout_data.phone.strip(),
            address_line=checkout_data.address_line.strip(),
            city=checkout_data.city.strip(),
            state=checkout_data.state.strip(),
            postal_code=checkout_data.postal_code.strip(),
            country=checkout_data.country.strip(),

            # Payment
            payment_method="cod",
            payment_status="pending",
            payment_reference=None,

            status="confirmed"
        )

        db.add(order)
        db.flush()

        # Create order items and release reserved stock
        for item in item_details:

            order_item = OrderItem(
                order_id=order.id,
                product_variant_id=item["variant_id"],
                quantity=item["quantity"],
                price=item["price"],
                total_price=item["total_price"]
            )

            db.add(order_item)

            item["inventory"].reserved_stock -= item["quantity"]

        # Increment coupon usage
        if applied_coupon:
            applied_coupon.used_count += 1

        # Mark cart as checked out
        cart.status = "checked_out"

        db.commit()
        db.refresh(order)

        # Load actual database order item IDs
        order = db.query(Order).options(
            joinedload(Order.items)
        ).filter(
            Order.id == order.id
        ).first()

        return order

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Checkout failed. Please try again."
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

    order = db.query(Order).options(
        joinedload(Order.items)
    ).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if (
        current_user.role != "admin"
        and str(order.customer_id) != str(current_user.id)
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only access your own order"
        )

    return order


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

    query = db.query(Order).options(
        joinedload(Order.items)
    )

    if current_user.role != "admin":
        query = query.filter(
            Order.customer_id == str(current_user.id)
        )

    return query.order_by(
        Order.id.desc()
    ).all()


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

    if status_data.status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    allowed_transitions = {
        "confirmed": ["processing", "cancelled"],
        "processing": ["shipped", "cancelled"],
        "shipped": ["delivered"],
        "delivered": [],
        "cancelled": []
    }

    if status_data.status not in allowed_transitions.get(
        order.status, []
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Cannot change order status from "
                f"{order.status} to {status_data.status}"
            )
        )

    try:
        if status_data.status == "cancelled":

            order_items = db.query(OrderItem).filter(
                OrderItem.order_id == order.id
            ).all()

            for item in order_items:

                inventory = db.query(Inventory).filter(
                    Inventory.product_variant_id == item.product_variant_id
                ).first()

                if not inventory:
                    raise HTTPException(
                        status_code=404,
                        detail="Inventory not found"
                    )

                inventory.available_stock += item.quantity

        order.status = status_data.status

        db.commit()
        db.refresh(order)

        return db.query(Order).options(
            joinedload(Order.items)
        ).filter(
            Order.id == order.id
        ).first()

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update order status"
        )
