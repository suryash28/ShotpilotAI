from backend.app.ai.rag.retriever import (
    metadata,
    semantic_search,
    get_product_details
)


print("\n========== HOME APPLIANCES ==========")

for product in metadata:

    name, description, category, price = (
        get_product_details(product["text"])
    )

    if category == "Home Appliances":

        print(
            f"{name} | "
            f"Rs.{price} | "
            f"{description}"
        )


queries = [
    "gaming laptop under 100000 rupees",
    "wireless keyboard and mouse",
    "washing machine for home",
    "smartphone under 30000 rupees",
    "smartwatch under 5000 rupees",
    "wireless headphones"
]


for query in queries:

    print("\n" + "=" * 60)
    print("QUERY:", query)
    print("=" * 60)

    results = semantic_search(
        query,
        top_k=3
    )

    if not results:
        print("No matching products found")

    for rank, product in enumerate(
        results,
        start=1
    ):

        name, description, category, price = (
            get_product_details(product["text"])
        )

        print(f"\nRank: {rank}")
        print(f"Name: {name}")
        print(f"Category: {category}")
        print(f"Price: Rs.{price}")
        print(f"Description: {description}")
        print(
            f"Score: "
            f"{product['score']:.4f}"
        )
