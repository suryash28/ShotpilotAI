from backend.app.database import SessionLocal
from backend.app.models.category import Category
from backend.app.models.product import Product

# Import all models so SQLAlchemy relationships
# are registered correctly.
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


def fix_product_categories():

    db = SessionLocal()

    try:

        # Find Laptops category
        laptops = (
            db.query(Category)
            .filter(Category.name == "Laptops")
            .first()
        )

        if not laptops:
            print("Laptops category not found.")
            return

        # Find Dell Inspiron 15
        dell = (
            db.query(Product)
            .filter(Product.name == "Dell Inspiron 15")
            .first()
        )

        if not dell:
            print("Dell Inspiron 15 not found.")
            return

        print(
            f"Dell current category ID: "
            f"{dell.category_id}"
        )

        # Move Dell to Laptops category
        dell.category_id = laptops.id

        db.commit()

        print(
            f"Dell new category ID: "
            f"{dell.category_id}"
        )

        print(
            "Dell Inspiron 15 successfully "
            "moved to Laptops category."
        )

    except Exception as e:

        db.rollback()

        print(
            f"Failed to update category: {e}"
        )

    finally:

        db.close()


if __name__ == "__main__":
    fix_product_categories()