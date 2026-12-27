import json
import requests
from sqlalchemy import MetaData, Table, select
from backend.app.database import engine

table = Table("products", MetaData(), autoload_with=engine)

with engine.connect() as conn:
    products = conn.execute(
        select(table.c.id, table.c.name)
        .where(table.c.id.between(13, 27))
        .order_by(table.c.id)
    ).all()

report = []

for product in products:
    print(f"Searching: {product.id} | {product.name}", flush=True)

    try:
        response = requests.get(
            "https://api.openverse.org/v1/images/",
            params={
                "q": product.name,
                "page_size": 5,
                "category": "photograph",
                "license_type": "commercial",
                "mature": "false",
            },
            timeout=30,
        )

        if response.status_code == 429:
            print("Rate limit reached. Stopping safely.")
            break

        response.raise_for_status()
        results = response.json().get("results", [])

        report.append({
            "id": product.id,
            "name": product.name,
            "candidates": [
                {
                    "title": item.get("title"),
                    "image_url": item.get("url"),
                    "source": item.get("foreign_landing_url"),
                    "license": item.get("license"),
                    "license_url": item.get("license_url"),
                }
                for item in results
            ],
        })

        print(f"Candidates found: {len(results)}", flush=True)

    except Exception as error:
        print(f"Error: {error}", flush=True)

with open("/tmp/laptop-image-candidates.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print(f"\nProducts searched: {len(report)}")
