
import ast
from pathlib import Path

from .scanner import read_source_file, scan_repository


def get_module_name(file_path: Path, root: Path) -> str:
    relative_path = file_path.relative_to(root).with_suffix("")

    parts = list(relative_path.parts)

    # Remove the src directory if present
    if parts and parts[0] == "src":
        parts.pop(0)

    # __init__.py represents the package itself
    if parts and parts[-1] == "__init__":
        parts.pop()

    return ".".join(parts)


def build_function_index(root_path: str | Path) -> dict:
    root = Path(root_path)

    function_index = {}

    python_files = scan_repository(root)

    for file_path in python_files:
        source_code = read_source_file(file_path)

        if source_code is None:
            continue

        try:
            tree = ast.parse(source_code)
        except SyntaxError:
            continue

        module_name = get_module_name(file_path, root)

        functions = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(node.name)

        function_index[module_name] = {
            "file": str(file_path.relative_to(root)),
            "functions": functions
        }

    return function_index


    tree = ast.parse(source_code)
    imports = []

    for node in ast.walk(tree):

        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    "module": alias.name,
                    "name": None,
                    "alias": alias.asname,
                    "level": 0
                })

        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imports.append({
                    "module": node.module,
                    "name": alias.name,
                    "alias": alias.asname,
                    "level": node.level
                })

    return imports


def extract_imports(source_code: str) -> list[dict]:
    """Extract imports and their relative import levels."""
    tree = ast.parse(source_code)
    imports = []

    for node in ast.walk(tree):

        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    "module": alias.name,
                    "name": None,
                    "alias": alias.asname,
                    "level": 0
                })

        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imports.append({
                    "module": node.module,
                    "name": alias.name,
                    "alias": alias.asname,
                    "level": node.level
                })

    return imports

def resolve_imports(
    imports: list[dict],
    function_index: dict
) -> list[dict]:
    """Resolve absolute imports against the repository function index."""

    resolved_imports = []

    for item in imports:
        module = item["module"]
        imported_name = item["name"]
        alias = item["alias"]

        target_module = None
        target_function = None

        if module in function_index:
            if imported_name is None:
                target_module = module

            elif imported_name in function_index[module]["functions"]:
                target_module = module
                target_function = imported_name

        resolved_imports.append({
            "module": module,
            "name": imported_name,
            "alias": alias,
            "target_module": target_module,
            "target_function": target_function,
            "resolved": target_module is not None
        })

    return resolved_imports
