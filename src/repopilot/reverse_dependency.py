
def build_reverse_graph(graph: dict[str, list[str]]) -> dict[str, list[str]]:
    reverse_graph = {}

    for caller, callees in graph.items():

        if caller not in reverse_graph:
            reverse_graph[caller] = []

        for callee in callees:

            if callee not in reverse_graph:
                reverse_graph[callee] = []

            reverse_graph[callee].append(caller)

    return reverse_graph

from repopilot.graph_traversal import bfs


def find_affected_functions(
    graph: dict[str, list[str]],
    changed_function: str
) -> list[str]:
    reverse_graph = build_reverse_graph(graph)

    affected_functions = bfs(reverse_graph, changed_function)

    # Exclude the function that was changed
    affected_functions.remove(changed_function)

    return affected_functions
