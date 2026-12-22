
from repopilot.context_extractor import (
    extract_class_context,
    extract_code_context,
    extract_function_context,
    extract_repository_context,
)


def test_extract_single_function():
    source_code = (
        "def greet():\n"
        "    print('Hello')\n"
    )

    result = extract_function_context(source_code)

    assert len(result) == 1
    assert result[0]["name"] == "greet"
    assert result[0]["start_line"] == 1
    assert result[0]["end_line"] == 2
    assert "print('Hello')" in result[0]["source_code"]


def test_extract_multiple_functions():
    source_code = (
        "def greet():\n"
        "    print('Hello')\n"
        "\n"
        "def goodbye():\n"
        "    print('Bye')\n"
    )

    result = extract_function_context(source_code)

    assert len(result) == 2
    assert result[0]["name"] == "greet"
    assert result[1]["name"] == "goodbye"


def test_extract_async_function():
    source_code = (
        "async def fetch_data():\n"
        "    return 'data'\n"
    )

    result = extract_function_context(source_code)

    assert len(result) == 1
    assert result[0]["name"] == "fetch_data"


def test_no_functions():
    source_code = "x = 10\nprint(x)"

    result = extract_function_context(source_code)

    assert result == []


def test_nested_function():
    source_code = (
        "def outer():\n"
        "    def inner():\n"
        "        return 10\n"
        "    return inner()\n"
    )

    result = extract_function_context(source_code)

    assert [item["name"] for item in result] == ["outer", "inner"]

def test_extract_single_class():
    source_code = (
        "class Student:\n"
        "    def greet(self):\n"
        "        print('Hello')\n"
    )

    result = extract_class_context(source_code)

    assert len(result) == 1
    assert result[0]["name"] == "Student"
    assert result[0]["start_line"] == 1
    assert result[0]["end_line"] == 3
    assert "def greet(self)" in result[0]["source_code"]


def test_extract_multiple_classes():
    source_code = (
        "class Student:\n"
        "    pass\n"
        "\n"
        "class Teacher:\n"
        "    pass\n"
    )

    result = extract_class_context(source_code)

    assert len(result) == 2
    assert result[0]["name"] == "Student"
    assert result[1]["name"] == "Teacher"


def test_extract_nested_class():
    source_code = (
        "class Outer:\n"
        "    class Inner:\n"
        "        pass\n"
    )

    result = extract_class_context(source_code)

    assert [item["name"] for item in result] == [
        "Outer",
        "Inner"
    ]


def test_no_classes():
    source_code = (
        "def greet():\n"
        "    print('Hello')\n"
    )

    result = extract_class_context(source_code)

    assert result == []


def test_class_source_code():
    source_code = (
        "class Calculator:\n"
        "    def add(self, a, b):\n"
        "        return a + b\n"
    )

    result = extract_class_context(source_code)

    assert "return a + b" in result[0]["source_code"]

def test_extract_code_context():
    source_code = (
        "class Calculator:\n"
        "    def add(self, a, b):\n"
        "        return a + b\n"
        "\n"
        "def greet():\n"
        "    print('Hello')\n"
    )

    result = extract_code_context(
        source_code,
        "calculator.py"
    )

    assert result["file"] == "calculator.py"
    assert len(result["symbols"]) == 3

    assert result["symbols"][0]["type"] == "class"
    assert result["symbols"][0]["name"] == "Calculator"

    assert result["symbols"][1]["type"] == "function"
    assert result["symbols"][1]["name"] == "add"

    assert result["symbols"][2]["name"] == "greet"


def test_extract_empty_file_context():
    result = extract_code_context("", "empty.py")

    assert result == {
        "file": "empty.py",
        "symbols": []
    }


def test_symbols_are_sorted_by_line():
    source_code = (
        "def first():\n"
        "    pass\n"
        "\n"
        "class Second:\n"
        "    pass\n"
    )

    result = extract_code_context(source_code, "sample.py")

    lines = [
        item["start_line"]
        for item in result["symbols"]
    ]

    assert lines == sorted(lines)

def test_extract_repository_context(tmp_path):
    (tmp_path / "main.py").write_text(
        "def greet():\n"
        "    print('Hello')\n",
        encoding="utf-8"
    )

    (tmp_path / "payment.py").write_text(
        "class Payment:\n"
        "    def process(self):\n"
        "        pass\n",
        encoding="utf-8"
    )

    result = extract_repository_context(tmp_path)

    assert len(result["files"]) == 2

    file_names = {
        item["file"] for item in result["files"]
    }

    assert file_names == {"main.py", "payment.py"}


def test_extract_nested_repository_context(tmp_path):
    utils = tmp_path / "utils"
    utils.mkdir()

    (utils / "calculator.py").write_text(
        "def add(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    result = extract_repository_context(tmp_path)

    assert len(result["files"]) == 1
    assert result["files"][0]["file"] == "utils/calculator.py"


def test_skip_invalid_python_file(tmp_path):
    (tmp_path / "valid.py").write_text(
        "def greet():\n"
        "    pass\n",
        encoding="utf-8"
    )

    (tmp_path / "invalid.py").write_text(
        "def broken(\n",
        encoding="utf-8"
    )

    result = extract_repository_context(tmp_path)

    assert len(result["files"]) == 1
    assert result["files"][0]["file"] == "valid.py"


def test_empty_repository_context(tmp_path):
    result = extract_repository_context(tmp_path)

    assert result == {
        "root": str(tmp_path),
        "files": []
    }
