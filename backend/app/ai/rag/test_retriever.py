from backend.app.ai.rag.retriever import semantic_search


query = "laptop for programming and machine learning"

results = semantic_search(
    query,
    top_k=3
)

print("\n==============================")
print("SEMANTIC SEARCH RESULTS")
print("==============================")

for result in results:
    print("\nProduct ID:", result["product_id"])
    print("Similarity Score:", result["score"])
    print("Product Information:")
    print(result["text"])