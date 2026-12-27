"""Add an idempotent demo catalogue for the empty storefront departments.

Preview with:
    python -m backend.app.scripts.seed_demo_categories

Apply with:
    python -m backend.app.scripts.seed_demo_categories --apply
"""

import argparse
import re

from sqlalchemy import select

from backend.app.database import SessionLocal
from backend.app.models.category import Category
from backend.app.models.inventory import Inventory
from backend.app.models.product import Product
from backend.app.models.product_variant import ProductVariant


# name, price in INR, short product specifications
CATALOG = {
    "Fashion": [
        ("Classic Cotton Crew T-Shirt", 799, "Regular fit, breathable cotton"),
        ("Everyday Oxford Shirt", 1499, "Long sleeve, cotton blend"),
        ("Relaxed Linen Shirt", 1899, "Lightweight linen blend"),
        ("Essential Polo Shirt", 1199, "Cotton pique, regular fit"),
        ("Slim Fit Chino Trousers", 1799, "Stretch cotton twill"),
        ("Straight Fit Denim Jeans", 2199, "Mid-rise, durable denim"),
        ("Everyday Jogger Pants", 1399, "Soft fleece, drawstring waist"),
        ("Women’s A-Line Midi Dress", 2499, "Woven fabric, side pockets"),
        ("Women’s Cotton Kurta", 1599, "Printed cotton, knee length"),
        ("Women’s Straight Trousers", 1399, "Comfort stretch, mid-rise"),
        ("Lightweight Hooded Jacket", 2799, "Water-resistant shell"),
        ("Classic Denim Jacket", 2999, "Cotton denim, button front"),
        ("Everyday Running Shorts", 999, "Quick-dry fabric, side pockets"),
        ("Unisex Crew Sweatshirt", 1899, "Brushed cotton blend"),
        ("Formal Tapered Trousers", 2299, "Wrinkle-resistant fabric"),
        ("Cotton Graphic T-Shirt", 899, "Soft jersey, printed front"),
        ("Women’s Ribbed Top", 999, "Stretch knit, short sleeve"),
        ("Casual Check Shirt", 1699, "Brushed cotton, regular fit"),
        ("Everyday Leggings", 1099, "Opaque stretch fabric"),
        ("Knit Cardigan", 2399, "Soft yarn, button front"),
    ],
    "Home & Living": [
        ("Cotton Bedsheet Set", 1999, "Double bed, 3-piece set"),
        ("Textured Cushion Cover Set", 699, "Set of 2, woven fabric"),
        ("Microfiber Bath Towel Set", 999, "Set of 2, quick-dry"),
        ("Ceramic Dinner Plate Set", 1799, "Set of 6, glazed ceramic"),
        ("Glass Storage Jar Set", 899, "Set of 3, airtight lids"),
        ("Stainless Steel Water Bottle", 599, "750 ml, insulated"),
        ("Bamboo Serving Tray", 799, "Natural bamboo, side handles"),
        ("Table Lamp with Fabric Shade", 1499, "Warm light, bedside size"),
        ("LED String Lights", 499, "Warm white, indoor use"),
        ("Cotton Door Mat", 399, "Absorbent, non-slip backing"),
        ("Laundry Storage Basket", 899, "Foldable fabric, 45 litre"),
        ("Adjustable Laptop Desk", 2499, "Foldable top, ventilated"),
        ("Wall Clock", 799, "Quiet sweep movement, 30 cm"),
        ("Nonstick Cookware Set", 2999, "3-piece aluminium set"),
        ("Handheld Milk Frother", 499, "Battery powered, stainless whisk"),
        ("Reusable Food Container Set", 699, "Set of 5, BPA-free"),
        ("Decorative Indoor Planter", 599, "Ceramic pot with drainage hole"),
        ("Lightweight Window Curtain Pair", 1299, "Room darkening, 2 panels"),
        ("Memory Foam Pillow", 1199, "Contoured support, washable cover"),
        ("Compact Shoe Rack", 1899, "Four tier, powder-coated frame"),
    ],
    "Accessories": [
        ("Everyday Laptop Backpack", 1799, "20 litre, padded laptop sleeve"),
        ("Compact Crossbody Bag", 1299, "Adjustable strap, zip closure"),
        ("Classic Bifold Wallet", 899, "Multiple card slots"),
        ("Polarized Sunglasses", 1499, "UV400 protection"),
        ("Reversible Casual Belt", 999, "Adjustable fit, metal buckle"),
        ("Stainless Steel Analog Watch", 2499, "Quartz movement, water resistant"),
        ("Minimal Pendant Necklace", 799, "Stainless steel, adjustable chain"),
        ("Everyday Hoop Earrings", 599, "Pair, lightweight alloy"),
        ("Soft Knit Winter Scarf", 899, "Warm acrylic knit"),
        ("Compact Travel Umbrella", 999, "Wind-resistant folding frame"),
        ("Canvas Tote Bag", 499, "Reusable cotton canvas"),
        ("Classic Baseball Cap", 699, "Adjustable back strap"),
        ("Card Holder Wallet", 499, "Slim profile, six card slots"),
        ("Leatherette Laptop Sleeve", 1199, "Fits laptops up to 14 inches"),
        ("Travel Organizer Pouch Set", 799, "Set of 3 zip pouches"),
    ],
    "Gaming": [
        ("Wired Mechanical Gaming Keyboard", 3499, "Tenkeyless layout, RGB lighting"),
        ("Wireless Gaming Mouse", 2499, "Adjustable DPI, six buttons"),
        ("Over-Ear Gaming Headset", 2999, "Noise-isolating mic, stereo sound"),
        ("Large Gaming Mouse Pad", 799, "Non-slip base, stitched edges"),
        ("USB Gaming Microphone", 1999, "Plug-and-play, desktop stand"),
        ("Laptop Cooling Stand", 1499, "Dual fans, adjustable height"),
        ("RGB Gaming Desk Light", 999, "USB powered, adjustable brightness"),
        ("Controller Charging Dock", 1299, "Dual controller charging"),
        ("Gaming Chair Cushion", 1199, "Memory foam seat support"),
        ("USB-C Game Capture Card", 3999, "1080p input, USB connection"),
        ("Wired USB Game Controller", 1599, "Dual vibration, PC compatible"),
        ("Gaming Headset Stand", 699, "Weighted base, cable holder"),
        ("Portable Console Carry Case", 999, "Padded interior, accessory pocket"),
        ("Ethernet Gaming Adapter", 1299, "Gigabit network connection"),
        ("Extended Desk Mat", 899, "Water-resistant, stitched edge"),
    ],
}


def sku_for(name: str) -> str:
    slug = re.sub(r"[^A-Z0-9]+", "-", name.upper()).strip("-")
    return f"SP-DEMO-{slug[:40]}"


def seed(apply: bool) -> None:
    db = SessionLocal()
    try:
        categories = {
            category.name.casefold(): category
            for category in db.scalars(select(Category)).all()
        }
        products = {
            product.name.casefold(): product
            for product in db.scalars(select(Product)).all()
        }

        planned = sum(
            1
            for items in CATALOG.values()
            for name, _, _ in items
            if name.casefold() not in products
        )
        print(f"New products planned: {planned}")
        for name, items in CATALOG.items():
            existing_category = categories.get(name.casefold())
            current_count = len(existing_category.products) if existing_category else 0
            additions = sum(1 for item, _, _ in items if item.casefold() not in products)
            print(f"{name}: {current_count} existing, {additions} to add")

        if not apply:
            print("Preview only. Pass --apply to write the catalogue.")
            return

        created = 0
        for category_name, items in CATALOG.items():
            category = categories.get(category_name.casefold())
            if category is None:
                category = Category(
                    name=category_name,
                    description=f"ShopPilot demo {category_name} catalogue",
                )
                db.add(category)
                db.flush()
                categories[category_name.casefold()] = category

            for name, price, specs in items:
                if name.casefold() in products:
                    continue

                product = Product(
                    name=name,
                    description=f"{specs}. Demo catalogue item for ShopPilot-AI.",
                    price=price,
                    category_id=category.id,
                    # Images stay empty until a correctly matched, licensed asset is reviewed.
                    image_url=None,
                )
                db.add(product)
                db.flush()

                variant = ProductVariant(
                    product_id=product.id,
                    variant_name="Default",
                    sku=sku_for(name),
                    price=price,
                )
                db.add(variant)
                db.flush()
                db.add(
                    Inventory(
                        product_variant_id=variant.id,
                        available_stock=25,
                        reserved_stock=0,
                    )
                )
                products[name.casefold()] = product
                created += 1

        db.commit()
        print(f"Products added: {created}")
        print("Each new product has a default variant and 25 units of demo stock.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="write the demo categories and products to the configured database",
    )
    seed(parser.parse_args().apply)
