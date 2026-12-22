
import numpy as np
import pytest

from repopilot.engine import RepoPilotEngine


class FakeEmbeddingModel:
    """Fake model for testing without loading the real ML model."""

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        return np.array(
            [[0.6, 0.8] for _ in texts],
            dtype=np.float32
        )


def test_engine_initialization():

    engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    assert engine.embedding_model is not None
    assert engine.index is None
    assert engine.metadata == []


def test_index_repository(tmp_path):

    (tmp_path / "sample.py").write_text(
        "def add(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    count = engine.index_repository(tmp_path)

    assert count == 1
    assert engine.index is not None
    assert len(engine.metadata) == 1


def test_ask_before_indexing():

    engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    with pytest.raises(RuntimeError):
        engine.ask("Explain the add function")


def test_index_empty_repository(tmp_path):

    engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    with pytest.raises(ValueError):
        engine.index_repository(tmp_path)


def test_save_and_load_index(tmp_path):

    source_file = tmp_path / "sample.py"

    source_file.write_text(
        "def add(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    engine.index_repository(tmp_path)

    storage_path = tmp_path / "saved_index"

    engine.save_index(storage_path)

    assert (storage_path / "vectors.npy").exists()
    assert (storage_path / "metadata.json").exists()

    # Create a fresh engine to test loading.
    new_engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    new_engine.load_index(storage_path)

    assert new_engine.index.ntotal == 1
    assert len(new_engine.metadata) == 1
    assert new_engine.metadata[0]["name"] == "add"


def test_save_before_indexing():

    engine = RepoPilotEngine(
        embedding_model=FakeEmbeddingModel()
    )

    with pytest.raises(RuntimeError):
        engine.save_index("saved_index")


class CountingEmbeddingModel:
    """Fake model that tracks the number of embedded texts."""

    def __init__(self):
        self.encoded_text_count = 0

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        self.encoded_text_count += len(texts)

        return np.array(
            [[0.6, 0.8] for _ in texts],
            dtype=np.float32
        )


def test_incremental_indexing_reuses_cached_embeddings(tmp_path):
    repository = tmp_path / "repository"
    storage = tmp_path / "storage"

    repository.mkdir()

    (repository / "first.py").write_text(
        "def first():\n    return 1\n",
        encoding="utf-8"
    )

    (repository / "second.py").write_text(
        "def second():\n    return 2\n",
        encoding="utf-8"
    )

    model = CountingEmbeddingModel()
    engine = RepoPilotEngine(embedding_model=model)

    engine.index_repository(repository, storage)

    assert model.encoded_text_count == 2

    engine.index_repository(repository, storage)

    # Second run should reuse both files' embeddings.
    assert model.encoded_text_count == 2


def test_incremental_indexing_updates_modified_file(tmp_path):
    repository = tmp_path / "repository"
    storage = tmp_path / "storage"

    repository.mkdir()

    first_file = repository / "first.py"
    second_file = repository / "second.py"

    first_file.write_text(
        "def first():\n    return 1\n",
        encoding="utf-8"
    )

    second_file.write_text(
        "def second():\n    return 2\n",
        encoding="utf-8"
    )

    model = CountingEmbeddingModel()
    engine = RepoPilotEngine(embedding_model=model)

    engine.index_repository(repository, storage)

    first_file.write_text(
        "def first():\n    return 100\n",
        encoding="utf-8"
    )

    engine.index_repository(repository, storage)

    # Only the modified file should be re-embedded.
    assert model.encoded_text_count == 3

    assert len(engine.metadata) == 2


def test_incremental_indexing_removes_deleted_file(tmp_path):
    repository = tmp_path / "repository"
    storage = tmp_path / "storage"

    repository.mkdir()

    first_file = repository / "first.py"
    second_file = repository / "second.py"

    first_file.write_text(
        "def first():\n    return 1\n",
        encoding="utf-8"
    )

    second_file.write_text(
        "def second():\n    return 2\n",
        encoding="utf-8"
    )

    model = CountingEmbeddingModel()
    engine = RepoPilotEngine(embedding_model=model)

    engine.index_repository(repository, storage)

    second_file.unlink()

    engine.index_repository(repository, storage)

    assert len(engine.metadata) == 1
    assert engine.metadata[0]["name"] == "first"

    # Deleted file should not require embedding generation.
    assert model.encoded_text_count == 2
