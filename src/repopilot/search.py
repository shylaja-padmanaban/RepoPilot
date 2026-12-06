
from pathlib import Path
from .repository_analyzer import analyze_repository


def search_code(
    metadata: list[dict],
    query: str,
    symbol_type: str | None = None
) -> list[dict]:

    if not query.strip():
        return []

    results = []
    query = query.lower()

    for item in metadata:
        name = item["name"].lower()

        if query in name:
            if symbol_type is None or item["type"] == symbol_type:
                results.append(item)

    return results


def search_repository(
    root_path: str | Path,
    query: str,
    symbol_type: str | None = None
) -> list[dict]:

    metadata = analyze_repository(root_path)

    return search_code(metadata, query, symbol_type)
