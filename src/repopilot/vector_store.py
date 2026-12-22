
import json
from pathlib import Path

import numpy as np


class NumpyVectorIndex:
    """Simple vector index using NumPy."""

    def __init__(self, dimension: int):
        self.d = dimension
        self.vectors = np.empty((0, dimension), dtype=np.float32)

    @property
    def ntotal(self) -> int:
        return len(self.vectors)

    def add(self, vectors: np.ndarray) -> None:
        if vectors.ndim != 2 or vectors.shape[1] != self.d:
            raise ValueError("Invalid vector dimensions.")

        self.vectors = np.vstack((self.vectors, vectors))

    def search(self, query: np.ndarray, k: int):
        if query.ndim != 2 or query.shape[1] != self.d:
            raise ValueError("Invalid query dimensions.")

        scores = query @ self.vectors.T

        k = min(k, self.ntotal)

        indices = np.argsort(-scores, axis=1)[:, :k]
        distances = np.take_along_axis(scores, indices, axis=1)

        return distances, indices


def create_vector_index(embedded_chunks: list[dict]) -> tuple:
    """Create a searchable vector index from code embeddings."""

    if not embedded_chunks:
        raise ValueError("No embeddings provided.")

    vectors = np.asarray(
        [item["embedding"] for item in embedded_chunks],
        dtype=np.float32
    )

    if vectors.ndim != 2:
        raise ValueError("Embeddings must have consistent dimensions.")

    index = NumpyVectorIndex(vectors.shape[1])
    index.add(vectors)

    metadata = [item["chunk"] for item in embedded_chunks]

    return index, metadata


def save_vector_store(index, metadata: list[dict], storage_path):
    """Save vectors and their metadata."""

    storage_path = Path(storage_path)
    storage_path.mkdir(parents=True, exist_ok=True)

    np.save(storage_path / "vectors.npy", index.vectors)

    with open(
        storage_path / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=4)


def load_vector_store(storage_path):
    """Load vectors and metadata."""

    storage_path = Path(storage_path)

    vectors = np.load(storage_path / "vectors.npy")

    index = NumpyVectorIndex(vectors.shape[1])
    index.add(vectors)

    with open(
        storage_path / "metadata.json",
        "r",
        encoding="utf-8"
    ) as file:
        metadata = json.load(file)

    return index, metadata
