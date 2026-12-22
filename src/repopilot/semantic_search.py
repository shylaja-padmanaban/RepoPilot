
import numpy as np


def semantic_code_search(
    query: str,
    model,
    index,
    metadata: list[dict],
    top_k: int = 5
) -> list[dict]:
    """Find code chunks semantically similar to a developer query."""

    if not query.strip():
        return []

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if index.ntotal == 0:
        return []

    # Convert the developer's question into an embedding.
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_vector = np.asarray(
        query_embedding,
        dtype=np.float32
    )

    # Search the vector index.
    scores, indices = index.search(
        query_vector,
        min(top_k, index.ntotal)
    )

    results = []

    for score, position in zip(scores[0], indices[0]):

        if position < 0 or position >= len(metadata):
            continue

        results.append({
            "chunk": metadata[int(position)],
            "score": float(score)
        })

    return results
