
from repopilot.hash_store import (
    load_file_hashes,
    save_file_hashes,
)


def test_save_and_load_file_hashes(tmp_path):
    hashes = {
        "main.py": "abc123",
        "utils.py": "xyz456"
    }

    save_file_hashes(hashes, tmp_path)

    loaded_hashes = load_file_hashes(tmp_path)

    assert loaded_hashes == hashes


def test_load_hashes_when_file_does_not_exist(tmp_path):
    result = load_file_hashes(tmp_path)

    assert result == {}


def test_save_creates_storage_directory(tmp_path):
    storage_path = tmp_path / ".repopilot"

    save_file_hashes({"main.py": "abc123"}, storage_path)

    assert (storage_path / "file_hashes.json").exists()
