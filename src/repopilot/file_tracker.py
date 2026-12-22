
import hashlib
from pathlib import Path


def calculate_file_hash(file_path: str | Path) -> str:
    """Calculate the SHA-256 hash of a file."""

    file_path = Path(file_path)

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()
