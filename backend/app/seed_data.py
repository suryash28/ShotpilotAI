from backend.app.database import SessionLocal

from backend.app.models.category import Category
from backend.app.models.product import Product
from backend.app.models.product_variant import ProductVariant
from backend.app.models.inventory import Inventory


CATEGORIES = [
    "Electronics",
    "Laptops",
    "Smartphones",
    "Audio",
    "Accessories",
    "Monitors",
]


PRODUCTS = [
    {
        "name": "HP Pavilion 15",
        "description": "Laptop for programming, data analysis and everyday productivity.",
        "price": 68000,
        "category": "Laptops",
        "variant_name": "16GB RAM / 512GB SSD",
        "sku": "HP-PAV-16-512",
        "stock": 8,
    },
    {
        "name": "Lenovo IdeaPad Slim 5",
        "description": "Slim laptop suitable for coding, office work and data science.",
        "price": 72000,
        "category": "Laptops",
        "variant_name": "16GB RAM / 512GB SSD",
        "sku": "LEN-IPS5-16-512",
        "stock": 7,
    },
    {
        "name": "ASUS VivoBook 15",
        "description": "Affordable laptop for students, programming and productivity.",
        "price": 62000,
        "category": "Laptops",
        "variant_name": "16GB RAM / 512GB SSD",
        "sku": "ASUS-VB15-16-512",
        "stock": 10,
    },
    {
        "name": "Samsung Galaxy S24",
        "description": "Premium smartphone for photography, productivity and everyday use.",
        "price": 74000,
        "category": "Smartphones",
        "variant_name": "8GB RAM / 256GB Storage",
        "sku": "SAM-S24-8-256",
        "stock": 12,
    },
    {
        "name": "OnePlus Nord 4",
        "description": "Performance-focused smartphone with fast charging and modern features.",
        "price": 32000,
        "category": "Smartphones",
        "variant_name": "8GB RAM / 128GB Storage",
        "sku": "OP-NORD4-8-128",
        "stock": 15,
    },
    {
        "name": "Redmi Note 14 Pro",
        "description": "Mid-range smartphone for entertainment, photography and daily tasks.",
        "price": 28000,
        "category": "Smartphones",
        "variant_name": "8GB RAM / 256GB Storage",
        "sku": "RED-N14P-8-256",
        "stock": 18,
    },
    {
        "name": "Sony WH-1000XM5",
        "description": "Wireless headphones designed for music, calls and noise isolation.",
        "price": 29000,
        "category": "Audio",
        "variant_name": "Black",
        "sku": "SONY-WH5-BLK",
        "stock": 6,
    },
    {
        "name": "JBL Tune 770NC",
        "description": "Wireless headphones for music, travel and everyday listening.",
        "price": 6500,
        "category": "Audio",
        "variant_name": "Black",
        "sku": "JBL-770NC-BLK",
        "stock": 20,
    },
    {
        "name": "Logitech K380 Keyboard",
        "description": "Compact wireless keyboard suitable for laptops and office work.",
        "price": 3200,
        "category": "Accessories",
        "variant_name": "Wireless",
        "sku": "LOG-K380-WL",
        "stock": 25,
    },
    {
        "name": "Logitech M331 Mouse",
        "description": "Wireless mouse designed for comfortable everyday computer use.",
        "price": 1800,
        "category": "Accessories",
        "variant_name": "Wireless",
        "sku": "LOG-M331-WL",
        "stock": 30,
    },
    {
        "name": "LG 24MP60G Monitor",
        "description": "24-inch monitor suitable for programming, office work and entertainment.",
        "price": 12500,
        "category": "Monitors",
        "variant_name": "24-inch Full HD",
        "sku": "LG-24MP60G",
        "stock": 10,
    },
    {
        "name": "Samsung 24-inch Monitor",
        "description": "Full HD monitor suitable for productivity, coding and multimedia.",
        "price": 14000,
        "category": "Monitors",
        "variant_name": "24-inch Full HD",
        "sku": "SAM-MON-24FHD",
        "stock": 9,
    },
]


def seed_database():

    db = SessionLocal()

    try:

        # -----------------------------------------
        # Create Categories
        # -----------------------------------------

        category_map = {}

        for category_name in CATEGORIES:

            category = (
                db.query(Category)
                .filter(Category.name == category_name)
                .first()
            )

            if not category:

                category = Category(
                    name=category_name
                )

                db.add(category)
                db.flush()

                print(
                    f"Created category: {category_name}"
                )

            category_map[category_name] = category.id

        # -----------------------------------------
        # Create Products
        # -----------------------------------------

        for data in PRODUCTS:

            existing_product = (
                db.query(Product)
                .filter(
                    Product.name == data["name"]
                )
                .first()
            )

            if existing_product:

                print(
                    f"Product already exists: "
                    f"{data['name']}"
                )

                continue

            product = Product(
                name=data["name"],
                description=data["description"],
                price=data["price"],
                category_id=category_map[
                    data["category"]
                ],
            )

            db.add(product)
            db.flush()

            # -------------------------------------
            # Product Variant
            # -------------------------------------

            variant = ProductVariant(
                product_id=product.id,
                variant_name=data["variant_name"],
                sku=data["sku"],
                price=data["price"],
            )

            db.add(variant)
            db.flush()

            # -------------------------------------
            # Inventory
            # -------------------------------------

            inventory = Inventory(
                product_variant_id=variant.id,
                available_stock=data["stock"],
                reserved_stock=0,
            )

            db.add(inventory)

            print(
                f"Created product: {data['name']}"
            )

        db.commit()

        print("\n================================")
        print("DATABASE SEEDING COMPLETED")
        print("================================")

    except Exception as e:

        db.rollback()


        print(
            f"\nSeeding failed: {str(e)}"

        )
        raise
    finally:

        db.close()


if __name__ == "__main__":
    seed_database()