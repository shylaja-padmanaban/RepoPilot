
import numpy as np
import pytest

from repopilot.semantic_search import semantic_code_search
from repopilot.vector_store import create_vector_index


class FakeEmbeddingModel:

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        return np.array([[1.0, 0.0, 0.0]], dtype=np.float32)


def test_semantic_code_search():

    embedded_chunks = [
        {
            "chunk": {
                "name": "calculate_total",
                "type": "function",
                "file": "utils.py"
            },
            "embedding": [0.9, 0.1, 0.0]
        },
        {
            "chunk": {
                "name": "send_email",
                "type": "function",
                "file": "email.py"
            },
            "embedding": [0.0, 0.0, 1.0]
        }
    ]

    index, metadata = create_vector_index(embedded_chunks)

    model = FakeEmbeddingModel()

    results = semantic_code_search(
        "Where is the total calculated?",
        model,
        index,
        metadata,
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["chunk"]["name"] == "calculate_total"
    assert results[0]["score"] > results[1]["score"]


def test_empty_query():

    model = FakeEmbeddingModel()

    index, metadata = create_vector_index([
        {
            "chunk": {"name": "calculate_total"},
            "embedding": [1.0, 0.0, 0.0]
        }
    ])

    results = semantic_code_search(
        "",
        model,
        index,
        metadata
    )

    assert results == []


def test_invalid_top_k():

    model = FakeEmbeddingModel()

    index, metadata = create_vector_index([
        {
            "chunk": {"name": "calculate_total"},
            "embedding": [1.0, 0.0, 0.0]
        }
    ])

    with pytest.raises(ValueError):
        semantic_code_search(
            "calculate total",
            model,
            index,
            metadata,
            top_k=0
        )
