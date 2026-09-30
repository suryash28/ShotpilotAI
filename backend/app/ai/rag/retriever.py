import json

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


INDEX_FILE = "backend/app/ai/rag/product_index.faiss"
METADATA_FILE = "backend/app/ai/rag/product_metadata.json"

MODEL_NAME = "all-MiniLM-L6-v2"


# Load model once
model = SentenceTransformer(MODEL_NAME)

# Load FAISS index
index = faiss.read_index(INDEX_FILE)

# Load metadata
with open(
    METADATA_FILE,
    "r",
    encoding="utf-8"
) as file:
    metadata = json.load(file)


def semantic_search(
    query: str,
    top_k: int = 3
):

    if not query.strip():
        return []

    # Create query embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = query_embedding.astype(
        np.float32
    )

    # Search FAISS
    scores, indices = index.search(
        query_embedding,
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(
        scores[0],
        indices[0]
    ):

        if idx == -1:
            continue

        results.append(
            {
                "product_id": metadata[idx]["product_id"],
                "score": float(score),
                "text": metadata[idx]["text"],
            }
        )

    return results