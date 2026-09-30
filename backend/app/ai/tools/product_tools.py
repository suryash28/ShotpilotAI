from typing import Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import or_
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.database import SessionLocal

# Import all models so SQLAlchemy relationships are registered
from backend.app.models.category import Category
from backend.app.models.product import Product
from backend.app.models.product_variant import ProductVariant
from backend.app.models.inventory import Inventory
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.user import User
from backend.app.models.review import Review
from backend.app.models.wishlist import Wishlist
from backend.app.models.coupon import Coupon


def search_products(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
):
    """
    Search products from the ShopPilot-AI database.

    Args:
        search: Search keyword for product name or description.
        category_id: Filter products by category ID.
        min_price: Minimum product price.
        max_price: Maximum product price.

    Returns:
        List of matching products.
    """

    db: Session = SessionLocal()

    try:
        query = db.query(Product)

        # Search by product name or description
        if search:
            keyword = f"%{search}%"

            query = query.filter(
                or_(
                    Product.name.ilike(keyword),
                    Product.description.ilike(keyword)
                )
            )

        # Category filter
        if category_id is not None:
            query = query.filter(
                Product.category_id == category_id
            )

        # Minimum price filter
        if min_price is not None:
            query = query.filter(
                Product.price >= min_price
            )

        # Maximum price filter
        if max_price is not None:
            query = query.filter(
                Product.price <= max_price
            )

        # Limit results for the AI agent
        products = query.limit(10).all()

        # No products found
        if not products:
            return "No matching products found."

        results = []

        for product in products:
            results.append(
                {
                    "id": product.id,
                    "name": product.name,
                    "description": product.description,
                    "price": float(product.price),
                    "category_id": product.category_id,
                }
            )

        return results

    finally:
        db.close()
def check_inventory(product_variant_id: int):
    """
    Check available inventory for a product variant.

    Args:
        product_variant_id: ID of the product variant.

    Returns:
        Inventory availability information.
    """

    db: Session = SessionLocal()

    try:
        inventory = (
            db.query(Inventory)
            .filter(
                Inventory.product_variant_id == product_variant_id
            )
            .first()
        )

        if not inventory:
            return {
                "error": "Inventory not found for this product variant."
            }

        return {
            "product_variant_id": product_variant_id,
            "available_stock": inventory.available_stock,
            "reserved_stock": inventory.reserved_stock,
            "is_available": inventory.available_stock > 0
        }

    finally:
        db.close()
def get_product_details(product_id: int):
    """
    Get detailed information about a product,
    including its variants and inventory information.

    Args:
        product_id: ID of the product.

    Returns:
        Product details with variants.
    """

    db: Session = SessionLocal()

    try:
        product = (
            db.query(Product)
            .filter(Product.id == product_id)
            .first()
        )

        if not product:
            return {
                "error": "Product not found."
            }

        variants = (
            db.query(ProductVariant)
            .filter(
                ProductVariant.product_id == product.id
            )
            .all()
        )

        variant_data = []

        for variant in variants:

            inventory = (
                db.query(Inventory)
                .filter(
                    Inventory.product_variant_id == variant.id
                )
                .first()
            )

            variant_info = {
                "variant_id": variant.id,
                "variant_name": variant.variant_name,
                "sku": variant.sku,
                "price": float(variant.price),
            }

            if inventory:
                variant_info["available_stock"] = inventory.available_stock
            else:
                variant_info["available_stock"] = 0

            variant_data.append(variant_info)

        return {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": float(product.price),
            "category_id": product.category_id,
            "variants": variant_data
        }

    finally:
        db.close()


        
def add_to_cart(
    customer_id: str,
    product_variant_id: int,
    quantity: int
):
    """
    Add a product variant to an active shopping cart.

    Args:
        customer_id: ID of the customer.
        product_variant_id: Product variant ID.
        quantity: Quantity to add.

    Returns:
        Updated cart information.
    """

    db: Session = SessionLocal()

    try:
        # -------------------------------------------------
        # Validate quantity
        # -------------------------------------------------

        if quantity <= 0:
            return {
                "error": "Quantity must be greater than 0."
            }

        # -------------------------------------------------
        # Check product variant
        # -------------------------------------------------

        variant = (
            db.query(ProductVariant)
            .filter(
                ProductVariant.id == product_variant_id
            )
            .first()
        )

        if not variant:
            return {
                "error": "Product variant not found."
            }

        # -------------------------------------------------
        # Check inventory
        # -------------------------------------------------

        inventory = (
            db.query(Inventory)
            .filter(
                Inventory.product_variant_id
                == product_variant_id
            )
            .first()
        )

        if not inventory:
            return {
                "error": "Inventory not found."
            }

        # -------------------------------------------------
        # Check stock
        # -------------------------------------------------

        if inventory.available_stock < quantity:
            return {
                "error": (
                    f"Insufficient stock. "
                    f"Only {inventory.available_stock} "
                    f"units are available."
                )
            }

        # -------------------------------------------------
        # Find active cart
        # -------------------------------------------------

        cart = (
            db.query(Cart)
            .filter(
                Cart.customer_id == str(customer_id),
                Cart.status == "active"
            )
            .first()
        )

        # -------------------------------------------------
        # Create cart if it doesn't exist
        # -------------------------------------------------

        if not cart:

            cart = Cart(
                customer_id=str(customer_id),
                status="active"
            )

            db.add(cart)
            db.flush()

        # -------------------------------------------------
        # Check existing cart item
        # -------------------------------------------------

        cart_item = (
            db.query(CartItem)
            .filter(
                CartItem.cart_id == cart.id,
                CartItem.product_variant_id
                == product_variant_id
            )
            .first()
        )

        # -------------------------------------------------
        # Existing item
        # -------------------------------------------------

        if cart_item:

            new_quantity = (
                cart_item.quantity + quantity
            )

            if inventory.available_stock < quantity:
                return {
                    "error": (
                        f"Insufficient stock. "
                        f"Only {inventory.available_stock} "
                        f"additional units are available."
                    )
                }

            cart_item.quantity = new_quantity

        # -------------------------------------------------
        # New item
        # -------------------------------------------------

        else:

            cart_item = CartItem(
                cart_id=cart.id,
                product_variant_id=product_variant_id,
                quantity=quantity
            )

            db.add(cart_item)

        # -------------------------------------------------
        # Reserve stock
        # -------------------------------------------------

        inventory.available_stock -= quantity
        inventory.reserved_stock += quantity

        db.commit()
        db.refresh(cart)

        return {
            "message": "Product added to cart successfully.",
            "cart_id": cart.id,
            "customer_id": str(customer_id),
            "product_variant_id": product_variant_id,
            "quantity_added": quantity,
            "cart_item_quantity": cart_item.quantity,
            "remaining_stock": inventory.available_stock
        }

    except Exception as e:

        db.rollback()

        return {
            "error": f"Failed to add product to cart: {str(e)}"
        }

    finally:
        db.close()

def get_cart_details(customer_id: str):
    """
    Get details of the customer's active cart.

    Args:
        customer_id: ID of the customer.

    Returns:
        Active cart details with products, variants,
        quantities and total.
    """

    db: Session = SessionLocal()

    try:
        # -------------------------------------------------
        # Find active cart
        # -------------------------------------------------

        cart = (
            db.query(Cart)
            .filter(
                Cart.customer_id == str(customer_id),
                Cart.status == "active"
            )
            .first()
        )

        if not cart:
            return {
                "message": "No active cart found.",
                "customer_id": str(customer_id),
                "items": [],
                "cart_total": 0
            }

        # -------------------------------------------------
        # Get cart items
        # -------------------------------------------------

        cart_items = (
            db.query(CartItem)
            .filter(
                CartItem.cart_id == cart.id
            )
            .all()
        )

        if not cart_items:
            return {
                "message": "Your cart is empty.",
                "cart_id": cart.id,
                "customer_id": str(customer_id),
                "items": [],
                "cart_total": 0
            }

        items = []
        cart_total = 0

        # -------------------------------------------------
        # Get product information
        # -------------------------------------------------

        for cart_item in cart_items:

            variant = (
                db.query(ProductVariant)
                .filter(
                    ProductVariant.id
                    == cart_item.product_variant_id
                )
                .first()
            )

            if not variant:
                continue

            product = (
                db.query(Product)
                .filter(
                    Product.id == variant.product_id
                )
                .first()
            )

            if not product:
                continue

            total_price = (
                float(variant.price)
                * cart_item.quantity
            )

            items.append(
                {
                    "cart_item_id": cart_item.id,
                    "product_variant_id": variant.id,
                    "product_name": product.name,
                    "variant_name": variant.variant_name,
                    "sku": variant.sku,
                    "price": float(variant.price),
                    "quantity": cart_item.quantity,
                    "total_price": total_price
                }
            )

            cart_total += total_price

        # -------------------------------------------------
        # Return cart
        # -------------------------------------------------

        return {
            "cart_id": cart.id,
            "customer_id": cart.customer_id,
            "status": cart.status,
            "items": items,
            "cart_total": cart_total
        }

    finally:
        db.close()


def remove_from_cart(
    customer_id: str,
    cart_item_id: int
):
    """
    Remove a cart item from the customer's active cart
    and restore the reserved inventory.

    Args:
        customer_id: ID of the customer.
        cart_item_id: ID of the cart item.

    Returns:
        Removal confirmation and updated stock information.
    """

    db: Session = SessionLocal()

    try:
        # -------------------------------------------------
        # Find cart item
        # -------------------------------------------------

        cart_item = (
            db.query(CartItem)
            .filter(
                CartItem.id == cart_item_id
            )
            .first()
        )

        if not cart_item:
            return {
                "error": "Cart item not found."
            }

        # -------------------------------------------------
        # Find cart
        # -------------------------------------------------

        cart = (
            db.query(Cart)
            .filter(
                Cart.id == cart_item.cart_id
            )
            .first()
        )

        if not cart:
            return {
                "error": "Cart not found."
            }

        # -------------------------------------------------
        # Check ownership
        # -------------------------------------------------

        if cart.customer_id != str(customer_id):
            return {
                "error": "You can only modify your own cart."
            }

        # -------------------------------------------------
        # Check cart status
        # -------------------------------------------------

        if cart.status != "active":
            return {
                "error": "Cart is not active."
            }

        # -------------------------------------------------
        # Find inventory
        # -------------------------------------------------

        inventory = (
            db.query(Inventory)
            .filter(
                Inventory.product_variant_id
                == cart_item.product_variant_id
            )
            .first()
        )

        if not inventory:
            return {
                "error": "Inventory not found."
            }

        # -------------------------------------------------
        # Store values before deletion
        # -------------------------------------------------

        removed_quantity = cart_item.quantity
        product_variant_id = cart_item.product_variant_id

        # -------------------------------------------------
        # Restore inventory
        # -------------------------------------------------

        inventory.available_stock += removed_quantity

        inventory.reserved_stock -= removed_quantity

        if inventory.reserved_stock < 0:
            inventory.reserved_stock = 0

        # -------------------------------------------------
        # Remove cart item
        # -------------------------------------------------

        db.delete(cart_item)

        db.commit()

        # -------------------------------------------------
        # Return result
        # -------------------------------------------------

        return {
            "message": "Item removed from cart successfully.",
            "customer_id": str(customer_id),
            "cart_id": cart.id,
            "cart_item_id": cart_item_id,
            "product_variant_id": product_variant_id,
            "removed_quantity": removed_quantity,
            "available_stock": inventory.available_stock,
            "reserved_stock": inventory.reserved_stock
        }

    except Exception as e:

        db.rollback()

        return {
            "error": f"Failed to remove item from cart: {str(e)}"
        }

    finally:
        db.close()

def update_cart_quantity(
    customer_id: str,
    cart_item_id: int,
    quantity: int
):
    """
    Update the quantity of an item in the customer's active cart.

    Args:
        customer_id: ID of the customer.
        cart_item_id: Cart item ID.
        quantity: New desired quantity.

    Returns:
        Updated cart item and inventory information.
    """

    db: Session = SessionLocal()

    try:
        # -------------------------------------------------
        # Validate quantity
        # -------------------------------------------------

        if quantity <= 0:
            return {
                "error": "Quantity must be greater than 0."
            }

        # -------------------------------------------------
        # Find cart item
        # -------------------------------------------------

        cart_item = (
            db.query(CartItem)
            .filter(
                CartItem.id == cart_item_id
            )
            .first()
        )

        if not cart_item:
            return {
                "error": "Cart item not found."
            }

        # -------------------------------------------------
        # Find cart
        # -------------------------------------------------

        cart = (
            db.query(Cart)
            .filter(
                Cart.id == cart_item.cart_id
            )
            .first()
        )

        if not cart:
            return {
                "error": "Cart not found."
            }

        # -------------------------------------------------
        # Check ownership
        # -------------------------------------------------

        if cart.customer_id != str(customer_id):
            return {
                "error": "You can only modify your own cart."
            }

        # -------------------------------------------------
        # Check cart status
        # -------------------------------------------------

        if cart.status != "active":
            return {
                "error": "Cart is not active."
            }

        # -------------------------------------------------
        # Find inventory
        # -------------------------------------------------

        inventory = (
            db.query(Inventory)
            .filter(
                Inventory.product_variant_id
                == cart_item.product_variant_id
            )
            .first()
        )

        if not inventory:
            return {
                "error": "Inventory not found."
            }

        # -------------------------------------------------
        # Calculate difference
        # -------------------------------------------------

        old_quantity = cart_item.quantity
        quantity_difference = quantity - old_quantity

        # -------------------------------------------------
        # Increasing quantity
        # -------------------------------------------------

        if quantity_difference > 0:

            if inventory.available_stock < quantity_difference:
                return {
                    "error": (
                        f"Insufficient stock. "
                        f"Only {inventory.available_stock} "
                        f"additional units are available."
                    )
                }

            inventory.available_stock -= quantity_difference
            inventory.reserved_stock += quantity_difference

        # -------------------------------------------------
        # Decreasing quantity
        # -------------------------------------------------

        elif quantity_difference < 0:

            quantity_to_restore = abs(
                quantity_difference
            )

            inventory.available_stock += quantity_to_restore
            inventory.reserved_stock -= quantity_to_restore

            if inventory.reserved_stock < 0:
                inventory.reserved_stock = 0

        # -------------------------------------------------
        # Update cart quantity
        # -------------------------------------------------

        cart_item.quantity = quantity

        db.commit()
        db.refresh(cart_item)

        # -------------------------------------------------
        # Return result
        # -------------------------------------------------

        return {
            "message": "Cart quantity updated successfully.",
            "customer_id": str(customer_id),
            "cart_id": cart.id,
            "cart_item_id": cart_item.id,
            "product_variant_id": cart_item.product_variant_id,
            "old_quantity": old_quantity,
            "new_quantity": quantity,
            "available_stock": inventory.available_stock,
            "reserved_stock": inventory.reserved_stock
        }

    except Exception as e:

        db.rollback()

        return {
            "error": f"Failed to update cart quantity: {str(e)}"
        }

    finally:
        db.close()

def apply_coupon_tool(
    customer_id: str,
    coupon_code: str
):
    """
    Validate a coupon against the customer's active cart
    and calculate the discounted amount.

    The coupon usage count is not changed here.
    Actual coupon usage should be recorded during checkout.
    """

    db: Session = SessionLocal()

    try:
        # -------------------------------------------------
        # Find active cart
        # -------------------------------------------------

        cart = (
            db.query(Cart)
            .filter(
                Cart.customer_id == str(customer_id),
                Cart.status == "active"
            )
            .first()
        )

        if not cart:
            return {
                "error": "No active cart found."
            }

        # -------------------------------------------------
        # Get cart items
        # -------------------------------------------------

        cart_items = (
            db.query(CartItem)
            .filter(
                CartItem.cart_id == cart.id
            )
            .all()
        )

        if not cart_items:
            return {
                "error": "Cart is empty."
            }

        # -------------------------------------------------
        # Calculate cart total
        # -------------------------------------------------

        cart_total = 0.0

        for item in cart_items:

            variant = (
                db.query(ProductVariant)
                .filter(
                    ProductVariant.id
                    == item.product_variant_id
                )
                .first()
            )

            if not variant:
                return {
                    "error": (
                        f"Product variant "
                        f"{item.product_variant_id} not found."
                    )
                }

            unit_price = (
                variant.price
                if variant.price is not None
                else variant.product.price
            )

            cart_total += (
                float(unit_price) * item.quantity
            )

        cart_total = round(cart_total, 2)

        # -------------------------------------------------
        # Find coupon
        # -------------------------------------------------

        code = coupon_code.strip().upper()

        coupon = (
            db.query(Coupon)
            .filter(
                Coupon.code == code
            )
            .first()
        )

        if not coupon:
            return {
                "error": "Invalid coupon code."
            }

        # -------------------------------------------------
        # Active check
        # -------------------------------------------------

        if not coupon.is_active:
            return {
                "error": "Coupon is inactive."
            }

        # -------------------------------------------------
        # Expiry check
        # -------------------------------------------------

        expiry_date = coupon.expiry_date

        if expiry_date.tzinfo is None:
            expiry_date = expiry_date.replace(
                tzinfo=timezone.utc
            )

        if expiry_date <= datetime.now(timezone.utc):
            return {
                "error": "Coupon has expired."
            }

        # -------------------------------------------------
        # Usage limit
        # -------------------------------------------------

        if (
            coupon.usage_limit is not None
            and coupon.used_count >= coupon.usage_limit
        ):
            return {
                "error": "Coupon usage limit has been reached."
            }

        # -------------------------------------------------
        # Minimum cart value
        # -------------------------------------------------

        if cart_total < coupon.min_cart_value:
            return {
                "error": (
                    f"Minimum cart value of "
                    f"{coupon.min_cart_value} required."
                )
            }

        # -------------------------------------------------
        # Calculate discount
        # -------------------------------------------------

        if coupon.discount_type == "percentage":

            discount_amount = (
                cart_total * coupon.discount_value
            ) / 100

            if coupon.max_discount is not None:
                discount_amount = min(
                    discount_amount,
                    coupon.max_discount
                )

        else:

            discount_amount = coupon.discount_value

        # -------------------------------------------------
        # Prevent discount > cart total
        # -------------------------------------------------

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

        # -------------------------------------------------
        # Return result
        # -------------------------------------------------

        return {
            "message": "Coupon is valid and can be applied.",
            "coupon_code": coupon.code,
            "cart_id": cart.id,
            "cart_total": cart_total,
            "discount_amount": discount_amount,
            "final_amount": final_amount
        }

    finally:
        db.close()

def checkout_cart(customer_id: str, coupon_code: str | None = None):
    db: Session = SessionLocal()

    try:
        # Find active cart
        cart = (
            db.query(Cart)
            .filter(
                Cart.customer_id == str(customer_id),
                Cart.status == "active"
            )
            .first()
        )

        if not cart:
            return {
                "success": False,
                "message": "No active cart found."
            }

        # Get cart items
        cart_items = (
            db.query(CartItem)
            .filter(CartItem.cart_id == cart.id)
            .all()
        )

        if not cart_items:
            return {
                "success": False,
                "message": "Cart is empty."
            }

        subtotal = 0.0

        # Calculate subtotal
        for item in cart_items:
            variant = (
                db.query(ProductVariant)
                .filter(ProductVariant.id == item.product_variant_id)
                .first()
            )

            if not variant:
                return {
                    "success": False,
                    "message": f"Product variant {item.product_variant_id} not found."
                }

            product = (
                db.query(Product)
                .filter(Product.id == variant.product_id)
                .first()
            )

            price = (
                variant.price
                if variant.price is not None
                else product.price
            )

            subtotal += price * item.quantity

        discount_amount = 0.0
        applied_coupon = None

        # Apply coupon if provided
        if coupon_code:
            normalized_code = coupon_code.strip().upper()

            coupon = (
                db.query(Coupon)
                .filter(Coupon.code == normalized_code)
                .first()
            )

            if not coupon:
                return {
                    "success": False,
                    "message": "Invalid coupon code."
                }

            now = datetime.now(timezone.utc)

            expiry = coupon.expiry_date

            if expiry.tzinfo is None:
                expiry = expiry.replace(tzinfo=timezone.utc)

            if not coupon.is_active:
                return {
                    "success": False,
                    "message": "Coupon is inactive."
                }

            if expiry < now:
                return {
                    "success": False,
                    "message": "Coupon has expired."
                }

            if (
                coupon.usage_limit is not None
                and coupon.used_count >= coupon.usage_limit
            ):
                return {
                    "success": False,
                    "message": "Coupon usage limit has been reached."
                }

            if subtotal < coupon.min_cart_value:
                return {
                    "success": False,
                    "message": (
                        f"Minimum cart value of "
                        f"₹{coupon.min_cart_value:.2f} "
                        f"is required."
                    )
                }

            if coupon.discount_type == "percentage":
                discount_amount = (
                    subtotal * coupon.discount_value / 100
                )
            else:
                discount_amount = coupon.discount_value

            if coupon.max_discount is not None:
                discount_amount = min(
                    discount_amount,
                    coupon.max_discount
                )

            discount_amount = min(
                discount_amount,
                subtotal
            )

            applied_coupon = coupon.code

        total_amount = subtotal - discount_amount

        # Create order
        order = Order(
            cart_id=cart.id,
            customer_id=str(customer_id),
            subtotal=subtotal,
            discount_amount=discount_amount,
            coupon_code=applied_coupon,
            total_amount=total_amount,
            status="confirmed"
        )

        db.add(order)
        db.flush()

        # Create order items
        for item in cart_items:

            variant = (
                db.query(ProductVariant)
                .filter(ProductVariant.id == item.product_variant_id)
                .first()
            )

            product = (
                db.query(Product)
                .filter(Product.id == variant.product_id)
                .first()
            )

            price = (
                variant.price
                if variant.price is not None
                else product.price
            )

            order_item = OrderItem(
                order_id=order.id,
                product_variant_id=item.product_variant_id,
                quantity=item.quantity,
                price=price,
                total_price=price * item.quantity
            )

            db.add(order_item)

            # Release reserved stock
            inventory = (
                db.query(Inventory)
                .filter(
                    Inventory.product_variant_id
                    == item.product_variant_id
                )
                .first()
            )

            if inventory:
                inventory.reserved_stock -= item.quantity

        # Increment coupon usage
        if applied_coupon:
            coupon.used_count += 1

        # Mark cart as checked out
        cart.status = "checked_out"

        db.commit()
        db.refresh(order)

        return {
            "success": True,
            "message": "Checkout completed successfully.",
            "order_id": order.id,
            "cart_id": cart.id,
            "subtotal": subtotal,
            "discount_amount": discount_amount,
            "coupon_code": applied_coupon,
            "total_amount": total_amount,
            "status": order.status
        }

    except Exception as e:
        db.rollback()

        return {
            "success": False,
            "message": f"Checkout failed: {str(e)}"
        }

    finally:
        db.close()