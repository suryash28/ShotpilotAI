from backend.app.ai.rag.recommendations import recommend_products


result = recommend_products(
    user_requirement=(
        "I need a laptop for programming "
        "and machine learning"
    ),
    top_k=3
)

print("\n==============================")
print("PRODUCT RECOMMENDATIONS")
print("==============================")

print(result)