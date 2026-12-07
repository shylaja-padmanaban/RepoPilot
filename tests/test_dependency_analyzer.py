from repopilot.dependency_analyzer import extract_function_calls


def test_detect_function_call():
    code = """
def calculate_total():
    calculate_tax()

def calculate_tax():
    return 100
"""

    results = extract_function_calls(code)

    assert len(results) == 1
    assert results[0]["caller"] == "calculate_total"
    assert results[0]["callee"] == "calculate_tax"


def test_detect_multiple_calls():
    code = """
def calculate_total():
    calculate_tax()
    calculate_discount()
"""

    results = extract_function_calls(code)

    assert len(results) == 2


def test_detect_method_call():
    code = """
def process():
    calculator.calculate()
"""

    results = extract_function_calls(code)

    assert results[0]["callee"] == "calculate"


def test_detect_nested_function_call():
    code = """
def outer():
    def inner():
        calculate_tax()

    inner()
"""

    results = extract_function_calls(code)

    assert len(results) == 2


def test_no_function_calls():
    code = """
def calculate_total():
    result = 100
    return result
"""

    results = extract_function_calls(code)

    assert results == []


def test_syntax_error():
    code = "def calculate_total(:"

    try:
        extract_function_calls(code)
        assert False, "Expected SyntaxError"
    except SyntaxError:
        pass

from repopilot.dependency_analyzer import build_dependency_graph


def test_build_dependency_graph():
    dependencies = [
        {"caller": "main", "callee": "calculate_total", "line": 2},
        {"caller": "calculate_total", "callee": "calculate_tax", "line": 5},
        {"caller": "calculate_total", "callee": "calculate_discount", "line": 6},
    ]

    graph = build_dependency_graph(dependencies)

    assert graph == {
        "main": ["calculate_total"],
        "calculate_total": ["calculate_tax", "calculate_discount"],
        "calculate_tax": [],
        "calculate_discount": [],
    }


def test_empty_dependency_graph():
    assert build_dependency_graph([]) == {}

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
