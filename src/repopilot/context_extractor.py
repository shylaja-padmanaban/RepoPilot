import ast
from pathlib import Path

from .scanner import read_source_file, scan_repository

code = """
def greet():
    print("Hello")
"""

tree = ast.parse(code)

for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef):
        print(node.name)
        print(node.lineno)
        print(node.end_lineno)


import ast


def extract_function_context(source_code: str) -> list[dict]:
    """Extract function names, line numbers, and source code."""

    tree = ast.parse(source_code)
    function_context = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function_source = ast.get_source_segment(source_code, node)

            function_context.append({
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "source_code": function_source
            })

    return function_context


def extract_class_context(source_code: str) -> list[dict]:
    """Extract class names, line numbers, and source code."""

    tree = ast.parse(source_code)

    class_context = []

    for node in ast.walk(tree):

        if isinstance(node, ast.ClassDef):

            class_source = ast.get_source_segment(
                source_code,
                node
            )

            class_context.append({
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "source_code": class_source
            })

    return class_context

def extract_code_context(
    source_code: str,
    file_path: str
) -> dict:
    """Combine function and class context for one source file."""

    functions = extract_function_context(source_code)
    classes = extract_class_context(source_code)

    symbols = []

    for item in functions:
        symbols.append({
            "type": "function",
            **item
        })

    for item in classes:
        symbols.append({
            "type": "class",
            **item
        })

    symbols.sort(key=lambda item: item["start_line"])

    return {
        "file": file_path,
        "symbols": symbols
    }

def extract_repository_context(root_path: str | Path) -> dict:
    """Extract code context from every Python file in a repository."""

    root = Path(root_path)

    python_files = scan_repository(root)

    repository_context = []

    for file_path in python_files:

        source_code = read_source_file(file_path)

        if source_code is None:
            continue

        try:
            relative_path = file_path.relative_to(root).as_posix()

            file_context = extract_code_context(
                source_code,
                relative_path
            )

            repository_context.append(file_context)

        except SyntaxError as error:
            print(f"Could not parse {file_path}: {error}")
            continue

    return {
        "root": str(root),
        "files": repository_context
    }
