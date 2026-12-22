
import numpy as np

from repopilot.embedding import generate_embeddings


class FakeEmbeddingModel:

    def encode(
        self,
        texts,
        convert_to_numpy,
        normalize_embeddings
    ):
        return np.array(
            [
                [0.6, 0.8],
                [0.8, 0.6]
            ],
            dtype=np.float32
        )


def test_generate_embeddings():

    chunks = [
        {
            "name": "add",
            "source_code": "def add(a, b): return a + b"
        },
        {
            "name": "subtract",
            "source_code": "def subtract(a, b): return a - b"
        }
    ]

    model = FakeEmbeddingModel()

    result = generate_embeddings(chunks, model)

    assert len(result) == 2
    assert result[0]["chunk"]["name"] == "add"
    assert result[1]["chunk"]["name"] == "subtract"
    assert result[0]["embedding"].shape == (2,)


def test_generate_embeddings_empty_chunks():

    result = generate_embeddings([], FakeEmbeddingModel())

    assert result == []
