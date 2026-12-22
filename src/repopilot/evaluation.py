def precision_at_k(
    retrieved: list[str],
    relevant: set[str],
    k: int
) -> float:
    """Calculate the fraction of top-k results that are relevant."""

    if k <= 0:
        raise ValueError("k must be greater than zero.")

    top_results = retrieved[:k]

    relevant_count = sum(
        item in relevant for item in top_results
    )

    return relevant_count / k


def recall_at_k(
    retrieved: list[str],
    relevant: set[str],
    k: int
) -> float:
    """Calculate the fraction of relevant items found in top-k."""

    if k <= 0:
        raise ValueError("k must be greater than zero.")

    if not relevant:
        return 0.0

    top_results = retrieved[:k]

    relevant_count = sum(
        item in relevant for item in top_results
    )

    return relevant_count / len(relevant)


def reciprocal_rank(
    retrieved: list[str],
    relevant: set[str]
) -> float:
    """Calculate the reciprocal rank of the first relevant result."""

    for rank, item in enumerate(retrieved, start=1):
        if item in relevant:
            return 1 / rank

    return 0.0


def mean_reciprocal_rank(
    query_results: list[tuple[list[str], set[str]]]
) -> float:
    """Calculate the average reciprocal rank across queries."""

    if not query_results:
        return 0.0

    total = sum(
        reciprocal_rank(retrieved, relevant)
        for retrieved, relevant in query_results
    )

    return total / len(query_results)

def get_chunk_id(chunk: dict) -> str:
    """Create a unique identifier for a code chunk."""

    return (
        f"{chunk['file']}::"
        f"{chunk['type']}::"
        f"{chunk['name']}::"
        f"{chunk['start_line']}"
    )


def evaluate_retrieval(
    results: list[dict],
    relevant_chunk_ids: set[str],
    k: int = 5
) -> dict:
    """Evaluate actual semantic search results."""

    if k <= 0:
        raise ValueError("k must be greater than zero.")

    retrieved_ids = [
        get_chunk_id(result["chunk"])
        for result in results
    ]

    return {
        "precision": precision_at_k(
            retrieved_ids,
            relevant_chunk_ids,
            k
        ),
        "recall": recall_at_k(
            retrieved_ids,
            relevant_chunk_ids,
            k
        ),
        "mrr": reciprocal_rank(
            retrieved_ids,
            relevant_chunk_ids
        )
    }