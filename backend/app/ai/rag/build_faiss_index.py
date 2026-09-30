import json
import os

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


DOCUMENTS_FILE = "backend/app/ai/rag/product_documents.json"
INDEX_FILE = "backend/app/ai/rag/product_index.faiss"
METADATA_FILE = "backend/app/ai/rag/product_metadata.json"

MODEL_NAME = "all-MiniLM-L6-v2"


def build_faiss_index():

    # ---------------------------------------------
    # Load product documents
    # ---------------------------------------------

    with open(
        DOCUMENTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        documents = json.load(file)

    if not documents:
        print("No product documents found.")
        return

    # ---------------------------------------------
    # Load embedding model
    # ---------------------------------------------

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    # ---------------------------------------------
    # Generate embeddings
    # ---------------------------------------------

    texts = [
        document["text"]
        for document in documents
    ]

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = embeddings.astype(
        np.float32
    )

    # ---------------------------------------------
    # Create FAISS index
    # ---------------------------------------------

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    # ---------------------------------------------
    # Save FAISS index
    # ---------------------------------------------

    faiss.write_index(
        index,
        INDEX_FILE
    )

    # ---------------------------------------------
    # Save metadata
    # ---------------------------------------------

    metadata = [
        {
            "product_id": document["product_id"],
            "text": document["text"]
        }
        for document in documents
    ]

    with open(
        METADATA_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nFAISS index created successfully.")
    print(f"Documents: {len(documents)}")
    print(f"Embedding dimension: {dimension}")
    print(f"Index file: {INDEX_FILE}")
    print(f"Metadata file: {METADATA_FILE}")


if __name__ == "__main__":
    build_faiss_index()

    