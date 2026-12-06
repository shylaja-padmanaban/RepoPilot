import ast


def extract_metadata(source_code):

    tree = ast.parse(source_code)

    metadata = []

    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):
            metadata.append({
                "type": "function",
                "name": node.name,
                "line": node.lineno
            })

        elif isinstance(node, ast.ClassDef):
            metadata.append({
                "type": "class",
                "name": node.name,
                "line": node.lineno
            })

        elif isinstance(node, ast.Import):
            for alias in node.names:
                metadata.append({
                    "type": "import",
                    "name": alias.name,
                    "line": node.lineno
                })

        elif isinstance(node, ast.ImportFrom):
            metadata.append({
                "type": "import",
                "name": node.module,
                "line": node.lineno
            })

    return metadata