
from pathlib import Path

from .context_extractor import extract_repository_context


def chunk_repository(root_path: str | Path) -> list[dict]:
    """Convert repository context into individual code chunks."""

    repository_context = extract_repository_context(root_path)
    chunks = []

    for file_context in repository_context["files"]:
        symbols = file_context["symbols"]
        file_path = file_context["file"]

        # Find the line ranges occupied by classes.
        class_ranges = [
            (symbol["start_line"], symbol["end_line"])
            for symbol in symbols
            if symbol["type"] == "class"
        ]

        for symbol in symbols:

            # Skip functions that are methods inside classes.
            if symbol["type"] == "function":
                is_method = any(
                    start <= symbol["start_line"] <= end
                    for start, end in class_ranges
                )

                if is_method:
                    continue

            chunk = {
                "type": symbol["type"],
                "name": symbol["name"],
                "file": file_path,
                "start_line": symbol["start_line"],
                "end_line": symbol["end_line"],
                "source_code": symbol["source_code"],
            }

            chunks.append(chunk)

    return chunks
