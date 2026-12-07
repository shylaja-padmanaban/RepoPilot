
import ast


def extract_function_calls(source_code: str) -> list[dict]:
    """Extract function calls and identify their calling functions."""

    tree = ast.parse(source_code)

    dependencies = []
    current_function = None

    class FunctionCallVisitor(ast.NodeVisitor):

        def visit_FunctionDef(self, node):
            nonlocal current_function

            previous_function = current_function
            current_function = node.name

            self.generic_visit(node)

            current_function = previous_function

        def visit_AsyncFunctionDef(self, node):
            self.visit_FunctionDef(node)

        def visit_Call(self, node):

            if current_function is not None:

                if isinstance(node.func, ast.Name):
                    called_function = node.func.id

                elif isinstance(node.func, ast.Attribute):
                    called_function = node.func.attr

                else:
                    called_function = None

                if called_function is not None:
                    dependencies.append({
                        "caller": current_function,
                        "callee": called_function,
                        "line": node.lineno
                    })

            self.generic_visit(node)

    visitor = FunctionCallVisitor()
    visitor.visit(tree)

    return dependencies
def build_dependency_graph(dependencies: list[dict]) -> dict[str, list[str]]:
    """Build a directed graph from detected function calls."""

    graph = {}

    for item in dependencies:
        caller = item["caller"]
        callee = item["callee"]

        if caller not in graph:
            graph[caller] = []

        if callee not in graph:
            graph[callee] = []

        graph[caller].append(callee)

    return graph