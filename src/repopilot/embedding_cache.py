
import hashlib
import json
from pathlib import Path

import numpy as np


def get_cache_filename(file_path: str) -> str:
    """Generate a stable cache filename for a repository file."""

    file_hash = hashlib.sha256(
        file_path.encode("utf-8")
    ).hexdigest()

    return f"{file_hash}.npz"




def save_cached_embeddings(
    file_path: str,
    embedded_chunks: list[dict],
    storage_path: str | Path
) -> None:
    """Save embeddings belonging to one source file."""

    storage_path = Path(storage_path) / "embeddings"
    cache_file = storage_path / get_cache_filename(file_path)

    if not embedded_chunks:
        cache_file.unlink(missing_ok=True)
        return

    storage_path.mkdir(parents=True, exist_ok=True)

    vectors = np.asarray(
        [item["embedding"] for item in embedded_chunks],
        dtype=np.float32
    )

    chunks = [
        item["chunk"]
        for item in embedded_chunks
    ]

    np.savez_compressed(
        cache_file,
        vectors=vectors,
        metadata=np.array(json.dumps(chunks))
    )


def load_cached_embeddings(
    file_path: str,
    storage_path: str | Path
) -> list[dict]:
    """Load previously saved embeddings for one source file."""

    cache_file = (
        Path(storage_path)
        / "embeddings"
        / get_cache_filename(file_path)
    )

    if not cache_file.exists():
        return []

    with np.load(cache_file, allow_pickle=False) as data:
        vectors = data["vectors"]
        chunks = json.loads(str(data["metadata"].item()))

    return [
        {
            "chunk": chunk,
            "embedding": vector
        }
        for chunk, vector in zip(chunks, vectors)
    ]
