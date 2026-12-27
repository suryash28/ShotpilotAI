import json

path = "backend/app/ai/rag/product_metadata.json"

with open(path, "r", encoding="utf-8") as file:
    products = json.load(file)

print("Total products:", len(products))

print("\n=== FIRST 3 RAW PRODUCTS ===")

for product in products[:3]:
    print(repr(product["text"][:500]))

print("\n=== TARGET PRODUCTS ===")

keywords = [
    "washing machine",
    "washer",
    "washing",
    "ideaPad",
    "gaming",
    "rtx",
    "wireless",
    "keyboard",
    "mouse"
]

for product in products:
    text = product["text"]
    lower = text.lower()

    if any(word.lower() in lower for word in keywords):
        print("-" * 40)
        print(repr(text[:500]))
