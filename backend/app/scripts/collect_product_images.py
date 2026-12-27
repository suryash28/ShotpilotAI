import json
import re
import time
from pathlib import Path

import requests
from sqlalchemy import MetaData, Table, select
from backend.app.database import engine

OUTPUT = Path("/tmp/shoppilot-images")
OUTPUT.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "ShopPilotAI/1.0 (Educational product catalog project)"
})

def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

def search_images(name):
    response = session.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": name,
            "gsrnamespace": 6,
            "gsrlimit": 8,
            "prop": "imageinfo",
            "iiprop": "url|mime|extmetadata",
            "iiurlwidth": 800,
            "format": "json",
            "formatversion": 2,
        },
        timeout=30,
    )
    response.raise_for_status()

    pages = response.json().get("query", {}).get("pages", [])
    results = []

    for page in pages:
        info = page.get("imageinfo", [{}])[0]
        mime = info.get("mime", "")

        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue

        metadata = info.get("extmetadata", {})

        results.append({
            "title": page["title"].replace("File:", ""),
            "url": info.get("thumburl", info.get("url")),
            "source": info.get("descriptionurl"),
            "license": metadata.get("LicenseShortName", {}).get("value", ""),
            "artist": metadata.get("Artist", {}).get("value", ""),
            "mime": mime,
        })

    return results

with engine.connect() as connection:
    products = connection.execute(
        select(products_table := Table(
            "products",
            MetaData(),
            autoload_with=engine
        ))
        .with_only_columns(
            products_table.c.id,
            products_table.c.name,
            products_table.c.image_url
        )
        .order_by(products_table.c.id)
    ).all()

manifest = []
report = []

for product in products:
    if product.image_url:
        continue

    print(f"Searching: {product.id} | {product.name}", flush=True)

    try:
        candidates = search_images(product.name)

        target = normalize(product.name)

        matched = [
            image for image in candidates
            if target in normalize(image["title"])
        ]

        if not matched:
            report.append({
                "id": product.id,
                "name": product.name,
                "status": "REVIEW_REQUIRED",
                "candidates": candidates,
            })
            continue

        image = matched[0]

        extension = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
        }[image["mime"]]

        filename = f"product-{product.id}{extension}"

        response = session.get(image["url"], timeout=30)
        response.raise_for_status()

        if not response.headers.get("Content-Type", "").startswith("image/"):
            raise ValueError("Invalid image response")

        (OUTPUT / filename).write_bytes(response.content)

        manifest.append({
            "id": product.id,
            "name": product.name,
            "filename": filename,
            "image_url": f"/product-images/{filename}",
            "source": image["source"],
            "license": image["license"],
            "artist": image["artist"],
        })

        print(f"Downloaded: {filename}", flush=True)

    except Exception as error:
        print(f"Skipped: {error}", flush=True)

        report.append({
            "id": product.id,
            "name": product.name,
            "status": "ERROR",
            "error": str(error),
        })

    time.sleep(0.5)

(OUTPUT / "manifest.json").write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

(OUTPUT / "review-report.json").write_text(
    json.dumps(report, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\nDownloaded:", len(manifest))
print("Needs review:", len(report))
