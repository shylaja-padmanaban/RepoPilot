
from pathlib import Path


def scan_repository(root_path):
    root = Path(root_path)

    ignored_dirs = {
        ".venv",
        ".git",
        "__pycache__",
        "venv",
        "node_modules"
    }

    python_files = []

    for item in root.rglob("*.py"):
        if any(folder in ignored_dirs for folder in item.parts):
            continue

        python_files.append(item)

    return python_files


def read_source_file(file_path):

    try:
        content = Path(file_path).read_text(encoding="utf-8")
        return content

    except (OSError, UnicodeDecodeError) as error:
        print(f"Could not read {file_path}: {error}")
        return None
