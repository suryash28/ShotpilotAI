import json

from backend.app.database import SessionLocal
from backend.app.models.product import Product
from backend.app.models.product_variant import ProductVariant
from backend.app.models.category import Category


def build_product_documents():

    db = SessionLocal()

    try:
        products = db.query(Product).all()

        documents = []

        for product in products:

            category = (
                db.query(Category)
                .filter(Category.id == product.category_id)
                .first()
            )

            variants = (
                db.query(ProductVariant)
                .filter(
                    ProductVariant.product_id == product.id
                )
                .all()
            )

            category_name = (
                category.name
                if category
                else "Unknown"
            )

            variant_text = []

            for variant in variants:

                variant_text.append(
                    f"""
Variant Name: {variant.variant_name}
SKU: {variant.sku}
Price: ₹{variant.price}
"""
                )

            document_text = f"""
Product ID: {product.id}

Product Name: {product.name}

Description:
{product.description or "No description available"}

Category:
{category_name}

Base Price:
₹{product.price}

Variants:
{"".join(variant_text)}

This product is available in the ShopPilot-AI e-commerce catalog.
"""

            documents.append(
                {
                    "product_id": product.id,
                    "text": document_text.strip()
                }
            )

        with open(
            "backend/app/ai/rag/product_documents.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                documents,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"Created {len(documents)} product documents."
        )

    finally:
        db.close()


if __name__ == "__main__":
    build_product_documents()