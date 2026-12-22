
import numpy as np

from repopilot.embedding_cache import (
    get_cache_filename,
    load_cached_embeddings,
    save_cached_embeddings,
)


def test_get_cache_filename():
    filename = get_cache_filename("src/main.py")

    assert filename.endswith(".npz")


def test_save_and_load_cached_embeddings(tmp_path):
    embedded_chunks = [
        {
            "chunk": {
                "name": "calculate",
                "file": "src/main.py",
                "source_code": "def calculate(): return 10"
            },
            "embedding": np.array([0.6, 0.8], dtype=np.float32)
        }
    ]

    save_cached_embeddings(
        "src/main.py",
        embedded_chunks,
        tmp_path
    )

    loaded = load_cached_embeddings(
        "src/main.py",
        tmp_path
    )

    assert len(loaded) == 1
    assert loaded[0]["chunk"]["name"] == "calculate"

    np.testing.assert_array_equal(
        loaded[0]["embedding"],
        embedded_chunks[0]["embedding"]
    )


def test_load_missing_cache(tmp_path):
    result = load_cached_embeddings(
        "missing.py",
        tmp_path
    )

    assert result == []


def test_different_files_have_different_cache_names():
    first = get_cache_filename("src/main.py")
    second = get_cache_filename("src/utils.py")

    assert first != second

def test_saving_empty_embeddings_removes_old_cache(tmp_path):
    embedded_chunks = [
        {
            "chunk": {
                "name": "calculate",
                "file": "src/main.py",
                "source_code": "def calculate(): return 10"
            },
            "embedding": np.array([0.6, 0.8], dtype=np.float32)
        }
    ]

    save_cached_embeddings(
        "src/main.py",
        embedded_chunks,
        tmp_path
    )

    save_cached_embeddings(
        "src/main.py",
        [],
        tmp_path
    )

    result = load_cached_embeddings("src/main.py", tmp_path)

    assert result == []
