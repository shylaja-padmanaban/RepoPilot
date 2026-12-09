
from collections import deque


def bfs(graph: dict[str, list[str]], start: str) -> list[str]:
    if start not in graph:
        return []

    visited = {start}
    queue = deque([start])
    traversal_order = []

    while queue:
        current = queue.popleft()
        traversal_order.append(current)

        for neighbor in graph.get(current, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    return traversal_order

def dfs(graph: dict[str, list[str]], start: str) -> list[str]:
    if start not in graph:
        return []

    visited = set()
    stack = [start]
    traversal_order = []

    while stack:
        current = stack.pop()

        if current not in visited:
            visited.add(current)
            traversal_order.append(current)

            for neighbor in reversed(graph.get(current, [])):
                if neighbor not in visited:
                    stack.append(neighbor)

    return traversal_order
