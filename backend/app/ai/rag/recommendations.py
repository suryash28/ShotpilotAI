from backend.app.ai.rag.retriever import semantic_search, detect_category


def recommend_products(user_requirement: str, top_k: int = 3):
    """Recommend only products that passed the retriever's constraints."""
    if not isinstance(user_requirement, str) or not user_requirement.strip():
        return {"success": False, "message": "Please provide your product requirements.", "recommendations": []}

    if not isinstance(top_k, int) or isinstance(top_k, bool) or not 1 <= top_k <= 10:
        return {"success": False, "message": "Please request between 1 and 10 products.", "recommendations": []}

    results = semantic_search(user_requirement.strip(), top_k=top_k)
    if not results:
        return {
            "success": False,
            "message": "No matching products were found in the current catalog for these requirements.",
            "recommendations": [],
        }

    return {
        "success": True,
        "requirement": user_requirement,
        "detected_category": detect_category(user_requirement),
        "recommendations": [
            {
                "product_id": item["product_id"],
                "similarity_score": item["score"],
                "product_information": item["text"],
            }
            for item in results
        ],
    }
