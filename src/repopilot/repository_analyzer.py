from pathlib import Path

from .analyzer import extract_metadata
from .scanner import read_source_file, scan_repository


def analyze_repository(root_path: str | Path) -> list[dict]:
    """Scan a repository and collect AST metadata for all valid Python files."""
    root = Path(root_path)
    python_files = scan_repository(root)
    results: list[dict] = []

    for file_path in python_files:
        source_code = read_source_file(file_path)
        if source_code is None:
            continue

        try:
            file_metadata = extract_metadata(source_code)
        except SyntaxError as error:
            print(f"Syntax error in {file_path}: {error}")
            continue
        except ValueError as error:
            print(f"Could not parse {file_path}: {error}")
            continue

        relative_path = str(file_path.relative_to(root))
        for item in file_metadata:
            results.append({
                "file": relative_path,
                **item,
            })

    return results
