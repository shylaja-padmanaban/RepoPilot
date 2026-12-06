
from repopilot.search import search_code


def test_partial_search():
    metadata = [
        {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
        {"file": "math.py", "type": "function", "name": "calculate_average", "line": 10},
    ]

    results = search_code(metadata, "calculate")

    assert len(results) == 2


def test_case_insensitive_search():
    metadata = [
        {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
    ]

    results = search_code(metadata, "CALCULATE")

    assert len(results) == 1


def test_type_filter():
    metadata = [
        {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
        {"file": "math.py", "type": "class", "name": "calculate_tool", "line": 2},
    ]

    results = search_code(metadata, "calculate", "function")

    assert len(results) == 1
    assert results[0]["type"] == "function"


def test_empty_search():
    metadata = [
        {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
    ]

    assert search_code(metadata, "") == []


def test_whitespace_search():
    metadata = [
        {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
    ]

    assert search_code(metadata, "   ") == []


def test_no_match():
    metadata = [
        {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
    ]

    assert search_code(metadata, "student") == []

def test_search_actual_repository(tmp_path):
    from repopilot.search import search_repository

    sample_file = tmp_path / "main.py"

    sample_file.write_text(
        "def calculate_total():\n"
        "    return 100\n"
        "\n"
        "class Student:\n"
        "    pass\n",
        encoding="utf-8"
    )

    results = search_repository(tmp_path, "calculate")

    assert len(results) == 1
    assert results[0]["name"] == "calculate_total"
    assert results[0]["file"] == "main.py"
