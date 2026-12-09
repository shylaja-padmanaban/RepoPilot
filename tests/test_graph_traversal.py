
from repopilot.graph_traversal import bfs, dfs


def test_bfs_traversal_order():
    graph = {
        "main": ["process_order"],
        "process_order": ["calculate_price", "validate_stock"],
        "calculate_price": ["apply_discount"],
        "validate_stock": [],
        "apply_discount": []
    }

    result = bfs(graph, "main")

    assert result == [
        "main",
        "process_order",
        "calculate_price",
        "validate_stock",
        "apply_discount"
    ]


def test_bfs_empty_graph():
    assert bfs({}, "main") == []


def test_bfs_missing_start():
    graph = {"main": ["calculate_price"]}

    assert bfs(graph, "unknown") == []


def test_bfs_with_cycle():
    graph = {
        "main": ["process_order"],
        "process_order": ["main"]
    }

    assert bfs(graph, "main") == ["main", "process_order"]


def test_bfs_single_node():
    graph = {"main": []}

    assert bfs(graph, "main") == ["main"]


def test_dfs_traversal_order():
    graph = {
        "main": ["process_order"],
        "process_order": ["calculate_price", "validate_stock"],
        "calculate_price": ["apply_discount"],
        "validate_stock": [],
        "apply_discount": []
    }

    result = dfs(graph, "main")

    assert result == [
        "main",
        "process_order",
        "calculate_price",
        "apply_discount",
        "validate_stock"
    ]


def test_dfs_empty_graph():
    assert dfs({}, "main") == []


def test_dfs_missing_start():
    graph = {"main": ["calculate_price"]}

    assert dfs(graph, "unknown") == []


def test_dfs_with_cycle():
    graph = {
        "main": ["process_order"],
        "process_order": ["main"]
    }

    assert dfs(graph, "main") == ["main", "process_order"]


def test_dfs_single_node():
    graph = {"main": []}

    assert dfs(graph, "main") == ["main"]
