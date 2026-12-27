import json
import re

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


INDEX_FILE = "backend/app/ai/rag/product_index.faiss"
METADATA_FILE = "backend/app/ai/rag/product_metadata.json"
MODEL_NAME = "all-MiniLM-L6-v2"


model = SentenceTransformer(MODEL_NAME)
index = faiss.read_index(INDEX_FILE)

with open(
    METADATA_FILE,
    "r",
    encoding="utf-8"
) as file:
    metadata = json.load(file)


CATEGORY_KEYWORDS = {
    "Fashion": [
        "fashion",
        "clothing",
        "clothes",
        "apparel",
        "shirt",
        "shirts",
        "dress",
        "dresses",
        "jeans",
        "trousers",
        "jacket",
        "jackets",
        "kurta",
        "leggings"
    ],
    "Home & Living": [
        "home and living",
        "home & living",
        "home decor",
        "homeware",
        "bedsheet",
        "bedsheets",
        "cushion",
        "curtains",
        "cookware",
        "kitchenware",
        "planter",
        "home essentials"
    ],
    "Accessories": [
        "accessories",
        "accessory",
        "backpack",
        "wallet",
        "sunglasses",
        "belt",
        "scarf",
        "umbrella",
        "tote bag",
        "watch",
        "necklace",
        "earrings"
    ],
    "Gaming": [
        "gaming",
        "gaming gear",
        "gaming setup",
        "gaming products"
    ],
    "Laptops": [
        "gaming laptop",
        "gaming laptops",
        "laptop",
        "laptops",
        "notebook"
    ],
    "Smartphones": [
        "smartphone",
        "smartphones",
        "cell phone",
        "cellphone",
        "phones",
        "phone",
        "mobile phone",
        "mobile",
        "iphone"
    ],
    "Headphones & Earbuds": [
        "headphone",
        "headphones",
        "earbuds",
        "earphones"
    ],
    "Smartwatches": [
        "smartwatch",
        "smartwatches",
        "smart watch"
    ],
    "Tablets": [
        "tablet",
        "tablets",
        "ipad"
    ],
    "Televisions": [
        "television",
        "televisions",
        "smart tv",
        "tv"
    ],
    "Cameras": [
        "camera",
        "cameras",
        "dslr",
        "mirrorless"
    ],
    "Keyboards & Mouse": [
        "keyboard",
        "keyboards",
        "mouse",
        "mice"
    ],
    "Speakers": [
        "speaker",
        "speakers",
        "soundbar"
    ],
    "Home Appliances": [
        "washing machine",
        "washing machines",
        "washer",
        "refrigerator",
        "fridge",
        "microwave",
        "vacuum cleaner",
        "water purifier",
        "air purifier",
        "air conditioner"
    ],
    "Gaming Accessories": [
        "gaming mouse",
        "gaming keyboard",
        "gaming headset",
        "game controller",
        "gaming controller"
    ],
    "Monitors": [
        "monitor",
        "monitors",
        "computer screen"
    ]
}


APPLIANCE_GROUPS = {
    "washing": [
        "washing machine",
        "washing machines",
        "washer",
        "laundry machine"
    ],
    "refrigerator": [
        "refrigerator",
        "fridge"
    ],
    "microwave": [
        "microwave"
    ],
    "vacuum": [
        "vacuum cleaner",
        "vacuum"
    ],
    "water purifier": [
        "water purifier"
    ],
    "air purifier": [
        "air purifier"
    ],
    "air conditioner": [
        "air conditioner"
    ]
}


def contains_keyword(text: str, keyword: str):
    pattern = (
        r"(?<!\w)"
        + re.escape(keyword)
        + r"(?!\w)"
    )

    return bool(
        re.search(
            pattern,
            text.lower()
        )
    )


def extract_budget(query: str):

    query = query.lower().replace(",", "")

    number = (
        r"(?:₹|rs\.?|inr)?\s*"
        r"(\d+(?:\.\d+)?)\s*"
        r"(lakh|lac|k)?"
    )

    patterns = [
        r"(?:under|below|less than|up to|"
        r"upto|within|maximum|max|"
        r"budget of|budget is)\s*"
        + number,

        r"(?:₹|rs\.?|inr)\s*"
        r"(\d+(?:\.\d+)?)\s*"
        r"(lakh|lac|k)?"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            query,
            re.IGNORECASE
        )

        if not match:
            continue

        value = float(match.group(1))
        unit = (match.group(2) or "").lower()

        if unit in ("lakh", "lac"):
            value *= 100000

        elif unit == "k":
            value *= 1000

        return value

    return None


def detect_category(query: str):

    matches = []

    for category, keywords in CATEGORY_KEYWORDS.items():

        for keyword in keywords:

            if contains_keyword(query, keyword):

                matches.append(
                    (len(keyword), category)
                )

    if not matches:
        return None

    return max(matches)[1]


def get_field(text: str, field: str):

    match = re.search(
        rf"^{re.escape(field)}:"
        r"[ \t]*\r?\n?"
        r"[ \t]*([^\r\n]+)",
        text,
        re.MULTILINE | re.IGNORECASE
    )

    return match.group(1).strip() if match else ""


def get_product_details(text: str):

    name = get_field(text, "Product Name")
    description = get_field(text, "Description")
    category = get_field(text, "Category")
    price_text = get_field(text, "Base Price")

    price_match = re.search(
        r"([\d,.]+)",
        price_text
    )

    price = None

    if price_match:

        price = float(
            price_match.group(1)
            .replace(",", "")
        )

    return name, description, category, price


def get_requested_appliance(query: str):

    for appliance, aliases in APPLIANCE_GROUPS.items():

        if any(
            contains_keyword(query, alias)
            for alias in aliases
        ):
            return appliance

    return None


def product_matches_query(
    query: str,
    name: str,
    description: str,
    category: str
):

    query = query.lower()

    product_text = (
        name + " " + description
    ).lower()

    # Keep explicit apparel item requests from being diluted by semantic
    # similarity (for example, suggesting trousers for a shirt query).
    apparel_intents = {
        "shirt": ("shirt", "shirts", "t-shirt", "t shirt", "tshirt", "tee", "polo"),
        "trouser": ("trouser", "trousers", "pants", "jeans"),
        "short": ("short", "shorts"),
        "jacket": ("jacket", "coat"),
        "shoe": ("shoe", "shoes", "sneaker", "sneakers", "footwear"),
        "dress": ("dress", "gown"),
        "top": ("top", "blouse", "tunic"),
        "hoodie": ("hoodie", "sweatshirt"),
    }

    for aliases in apparel_intents.values():
        if any(contains_keyword(query, alias) for alias in aliases):
            if not any(contains_keyword(product_text, alias) for alias in aliases):
                return False

    # Materials and practical features that shoppers explicitly request must
    # be present in the catalog text before a product can be recommended.
    required_terms = (
        "cotton", "linen", "wool", "silk", "leather", "denim",
        "waterproof", "water resistant", "wireless", "bluetooth",
    )
    for term in required_terms:
        if contains_keyword(query, term) and not contains_keyword(product_text, term):
            return False

    # Gaming laptop must have actual gaming evidence
    gaming_query = (
        contains_keyword(query, "gaming")
        or contains_keyword(query, "gaming laptop")
    )

    if category == "Laptops" and gaming_query:

        gaming_terms = [
            "gaming",
            "rtx",
            "gtx",
            "geforce",
            "radeon rx",
            "arc graphics"
        ]

        if not any(
            contains_keyword(product_text, term)
            for term in gaming_terms
        ):
            return False

    # Wireless keyboard or mouse
    if (
        category in (
            "Keyboards & Mouse",
            "Accessories",
            "Gaming Accessories"
        )
        and contains_keyword(query, "wireless")
    ):

        keyboard_mouse_query = any(
            contains_keyword(query, term)
            for term in [
                "keyboard",
                "keyboards",
                "mouse",
                "mice"
            ]
        )

        if keyboard_mouse_query:

            wireless_terms = [
                "wireless",
                "bluetooth",
                "2.4ghz",
                "2.4 ghz"
            ]

            if not any(
                contains_keyword(product_text, term)
                for term in wireless_terms
            ):
                return False

            if contains_keyword(
                product_text,
                "wired"
            ) and not contains_keyword(
                product_text,
                "wireless"
            ):
                return False

    # Match the requested appliance type
    requested_appliance = get_requested_appliance(
        query
    )

    if requested_appliance is not None:

        aliases = APPLIANCE_GROUPS[
            requested_appliance
        ]

        if not any(
            contains_keyword(product_text, alias)
            for alias in aliases
        ):
            return False

    return True


def semantic_search(
    query: str,
    top_k: int = 3
):

    if not query or not query.strip():
        return []

    if top_k <= 0 or index.ntotal == 0:
        return []

    max_budget = extract_budget(query)
    requested_category = detect_category(query)

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype(np.float32)

    scores, indices = index.search(
        query_embedding,
        index.ntotal
    )

    results = []

    for score, idx in zip(
        scores[0],
        indices[0]
    ):

        if idx < 0 or idx >= len(metadata):
            continue

        product = metadata[idx]
        text = product["text"]

        name, description, category, price = (
            get_product_details(text)
        )

        # Maximum budget filter
        if max_budget is not None:

            if price is None:
                continue

            if price > max_budget:
                continue

        # Category filter
        if requested_category is not None:

            allowed_categories = {
                requested_category
            }

            if requested_category == (
                "Headphones & Earbuds"
            ):
                allowed_categories.add("Audio")

            if requested_category == "Gaming":
                allowed_categories.update({
                    "Gaming Accessories",
                    "Keyboards & Mouse",
                    "Accessories",
                })

            if requested_category == (
                "Keyboards & Mouse"
            ):
                allowed_categories.add(
                    "Accessories"
                )

            if category not in allowed_categories:
                continue

        # Product-specific relevance filters
        if not product_matches_query(
            query,
            name,
            description,
            category
        ):
            continue

        results.append(
            {
                "product_id": product["product_id"],
                "score": float(score),
                "text": text
            }
        )

        if len(results) >= top_k:
            break

    return results
