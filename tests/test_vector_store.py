
import pytest

from repopilot.vector_store import (
    create_vector_index,
    load_vector_store,
    save_vector_store,
)


def test_create_vector_index():

    embedded_chunks = [
        {
            "chunk": {
                "name": "calculate_total",
                "type": "function",
                "file": "utils.py"
            },
            "embedding": [0.1, 0.2, 0.3]
        },
        {
            "chunk": {
                "name": "calculate_discount",
                "type": "function",
                "file": "discount.py"
            },
            "embedding": [0.4, 0.5, 0.6]
        }
    ]

    index, metadata = create_vector_index(embedded_chunks)

    assert index.ntotal == 2
    assert index.d == 3
    assert len(metadata) == 2
    assert metadata[0]["name"] == "calculate_total"


def test_empty_embeddings():

    with pytest.raises(ValueError):
        create_vector_index([])


def test_save_and_load_vector_store(tmp_path):

    embedded_chunks = [
        {
            "chunk": {
                "name": "calculate_total",
                "type": "function"
            },
            "embedding": [0.1, 0.2, 0.3]
        }
    ]

    index, metadata = create_vector_index(embedded_chunks)

    save_vector_store(index, metadata, tmp_path)

    loaded_index, loaded_metadata = load_vector_store(tmp_path)

    assert loaded_index.ntotal == 1
    assert loaded_index.d == 3
    assert loaded_metadata[0]["name"] == "calculate_total"
