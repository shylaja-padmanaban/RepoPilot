
from repopilot.dependency_analyzer import build_reverse_dependency_graph


def test_build_reverse_dependency_graph():

    graph = {
        "main": ["order"],
        "order": ["payment", "inventory"],
        "payment": ["database"],
        "inventory": [],
        "database": []
    }

    result = build_reverse_dependency_graph(graph)

    expected = {
        "main": [],
        "order": ["main"],
        "payment": ["order"],
        "inventory": ["order"],
        "database": ["payment"]
    }

    assert result == expected

from repopilot.reverse_dependency import build_reverse_graph


def test_build_reverse_graph():
    graph = {
        "main": ["process_order"],
        "process_order": ["calculate_price"],
        "calculate_price": ["apply_discount"],
        "apply_discount": []
    }

    result = build_reverse_graph(graph)

    expected = {
        "main": [],
        "process_order": ["main"],
        "calculate_price": ["process_order"],
        "apply_discount": ["calculate_price"]
    }

    assert result == expected


def test_reverse_graph_with_multiple_callers():
    graph = {
        "main": ["calculate_price"],
        "checkout": ["calculate_price"],
        "calculate_price": []
    }

    result = build_reverse_graph(graph)

    assert result["calculate_price"] == ["main", "checkout"]


def test_reverse_graph_empty():
    assert build_reverse_graph({}) == {}


def test_reverse_graph_with_cycle():
    graph = {
        "main": ["process_order"],
        "process_order": ["main"]
    }

    result = build_reverse_graph(graph)

    assert result == {
        "main": ["process_order"],
        "process_order": ["main"]
    }

from repopilot.reverse_dependency import find_affected_functions


def test_find_direct_and_indirect_affected_functions():
    graph = {
        "main": ["process_order"],
        "process_order": ["calculate_price"],
        "calculate_price": ["apply_discount"],
        "apply_discount": []
    }

    result = find_affected_functions(graph, "calculate_price")

    assert result == ["process_order", "main"]


def test_find_affected_functions_with_multiple_callers():
    graph = {
        "main": ["calculate_price"],
        "checkout": ["calculate_price"],
        "calculate_price": []
    }

    result = find_affected_functions(graph, "calculate_price")

    assert result == ["main", "checkout"]


def test_no_affected_functions():
    graph = {
        "main": [],
        "checkout": []
    }

    assert find_affected_functions(graph, "main") == []


def test_affected_functions_with_cycle():
    graph = {
        "main": ["process_order"],
        "process_order": ["main"]
    }

    result = find_affected_functions(graph, "main")

    assert result == ["process_order"]
