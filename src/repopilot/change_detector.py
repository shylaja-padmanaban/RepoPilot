
from pathlib import Path

from repopilot.file_tracker import calculate_file_hash
from repopilot.scanner import scan_repository


def detect_changes(
    root_path: str | Path,
    previous_hashes: dict[str, str]
) -> dict:
    """Detect added, modified, unchanged and deleted files."""

    root = Path(root_path)

    current_hashes = {}

    for file_path in scan_repository(root):
        relative_path = file_path.relative_to(root).as_posix()

        current_hashes[relative_path] = calculate_file_hash(file_path)

    added = []
    modified = []
    unchanged = []

    for file_path, current_hash in current_hashes.items():

        if file_path not in previous_hashes:
            added.append(file_path)

        elif previous_hashes[file_path] != current_hash:
            modified.append(file_path)

        else:
            unchanged.append(file_path)

    deleted = [
        file_path
        for file_path in previous_hashes
        if file_path not in current_hashes
    ]

    return {
        "added": added,
        "modified": modified,
        "unchanged": unchanged,
        "deleted": deleted,
        "current_hashes": current_hashes
    }
