from backend.app.ai.rag.retriever import semantic_search


def detect_category(user_requirement: str):
    """
    Detect the likely product category from the
    user's natural-language requirement.
    """

    text = user_requirement.lower()

    # Laptop intent
    laptop_keywords = [
        "laptop",
        "notebook",
        "programming",
        "machine learning",
        "data science",
        "coding",
        "developer",
        "development"
    ]

    if any(keyword in text for keyword in laptop_keywords):
        return "Laptops"

    # Smartphone intent
    smartphone_keywords = [
        "smartphone",
        "phone",
        "mobile",
        "android",
        "iphone"
    ]

    if any(keyword in text for keyword in smartphone_keywords):
        return "Smartphones"

    # Audio intent
    audio_keywords = [
        "headphone",
        "headphones",
        "earphone",
        "earphones",
        "earbuds",
        "audio",
        "music",
        "speaker"
    ]

    if any(keyword in text for keyword in audio_keywords):
        return "Audio"

    # Monitor intent
    monitor_keywords = [
        "monitor",
        "display",
        "screen"
    ]

    if any(keyword in text for keyword in monitor_keywords):
        return "Monitors"

    # Accessories intent
    accessory_keywords = [
        "keyboard",
        "mouse",
        "accessory",
        "accessories"
    ]

    if any(keyword in text for keyword in accessory_keywords):
        return "Accessories"

    return None


def recommend_products(
    user_requirement: str,
    top_k: int = 3
):
    """
    Recommend products based on natural-language
    user requirements using semantic search and
    category-aware filtering.
    """

    # ---------------------------------------------
    # Validate input
    # ---------------------------------------------

    if not user_requirement.strip():

        return {
            "success": False,
            "message": "Please provide your product requirements."
        }

    # ---------------------------------------------
    # Detect product category
    # ---------------------------------------------

    detected_category = detect_category(
        user_requirement
    )

    # ---------------------------------------------
    # Retrieve more candidates from FAISS
    #
    # We retrieve all available products so that
    # category filtering does not accidentally remove
    # the correct products.
    # ---------------------------------------------

    results = semantic_search(
        query=user_requirement,
        top_k=13
    )

    if not results:

        return {
            "success": False,
            "message": "No relevant products found."
        }

    # ---------------------------------------------
    # Category filtering
    # ---------------------------------------------

    if detected_category:

        category_results = []

        for result in results:

            product_information = result["text"]

            if f"Category:\n{detected_category}" in product_information:

                category_results.append(result)

        # Use category-filtered results if available
        if category_results:

            results = category_results

    # ---------------------------------------------
    # Limit final recommendations
    # ---------------------------------------------

    results = results[:top_k]

    # ---------------------------------------------
    # Build recommendation response
    # ---------------------------------------------

    recommendations = []

    for result in results:

        recommendations.append(
            {
                "product_id": result["product_id"],
                "similarity_score": result["score"],
                "product_information": result["text"]
            }
        )

    # ---------------------------------------------
    # Final response
    # ---------------------------------------------

    response = {
        "success": True,
        "requirement": user_requirement,
        "recommendations": recommendations
    }

    if detected_category:

        response["detected_category"] = detected_category

    return response