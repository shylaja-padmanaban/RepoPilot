
from repopilot.dependency_analyzer import find_affected_nodes


def test_find_affected_nodes():

    graph = {
        "main": ["order"],
        "order": ["payment", "inventory"],
        "payment": ["database"],
        "inventory": [],
        "database": []
    }

    result = find_affected_nodes(graph, "database")

    expected = ["payment", "order", "main"]

    assert result == expected
