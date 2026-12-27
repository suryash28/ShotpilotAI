from backend.app.ai.rag.retriever import semantic_search


queries = [
    "gaming laptop under 100000 rupees",
    "smartphone under 30000 rupees",
    "wireless headphones",
    "smartwatch under 5000 rupees",
    "television for home entertainment",
    "tablet for online classes",
    "camera for photography",
    "wireless keyboard and mouse",
    "washing machine for home",
    "bluetooth speaker for music"
]


def main():

    for query in queries:

        print("\n" + "=" * 65)
        print(f"QUERY: {query}")
        print("=" * 65)

        try:
            results = semantic_search(
                query,
                top_k=3
            )

            for index, result in enumerate(
                results,
                start=1
            ):

                print(
                    f"\nRank: {index}"
                )

                print(
                    f"Product ID: {result['product_id']}"
                )

                print(
                    f"Similarity Score: "
                    f"{float(result['score']):.4f}"
                )

                lines = result["text"].splitlines()

                for position, line in enumerate(lines):

                    if line.startswith("Product Name:"):
                        print(line)

                    if line.startswith("Category:"):
                        print(line)

                        if position + 1 < len(lines):
                            print(lines[position + 1])

                    if line.startswith("Base Price:"):

                        if position + 1 < len(lines):
                            print(
                                "Price:",
                                lines[position + 1]
                            )

        except Exception as error:

            print(
                f"Search failed: {error}"
            )


if __name__ == "__main__":
    main()
