
import json
from pathlib import Path


def save_file_hashes(
    hashes: dict[str, str],
    storage_path: str | Path
) -> None:
    """Save file hashes to a JSON file."""

    storage_path = Path(storage_path)
    storage_path.mkdir(parents=True, exist_ok=True)

    hash_file = storage_path / "file_hashes.json"

    with hash_file.open("w", encoding="utf-8") as file:
        json.dump(hashes, file, indent=4)


def load_file_hashes(
    storage_path: str | Path
) -> dict[str, str]:
    """Load previously saved file hashes."""

    hash_file = Path(storage_path) / "file_hashes.json"

    if not hash_file.exists():
        return {}

    with hash_file.open("r", encoding="utf-8") as file:
        return json.load(file)
