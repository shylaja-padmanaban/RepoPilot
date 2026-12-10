
from repopilot.cross_file_analyzer import (
    build_function_index,
    extract_imports,
    get_module_name,
    resolve_imports,
)


def test_build_function_index(tmp_path):
    main_file = tmp_path / "main.py"
    main_file.write_text(
        "def checkout():\n"
        "    pass\n",
        encoding="utf-8"
    )

    utils_file = tmp_path / "utils.py"
    utils_file.write_text(
        "def calculate_total():\n"
        "    pass\n",
        encoding="utf-8"
    )

    result = build_function_index(tmp_path)

    assert result["main"]["functions"] == ["checkout"]
    assert result["utils"]["functions"] == ["calculate_total"]


def test_module_name_with_src_directory(tmp_path):
    file_path = tmp_path / "src" / "repopilot" / "scanner.py"
    file_path.parent.mkdir(parents=True)
    file_path.write_text("", encoding="utf-8")

    result = get_module_name(file_path, tmp_path)

    assert result == "repopilot.scanner"


def test_module_name_for_init_file(tmp_path):
    file_path = tmp_path / "src" / "repopilot" / "__init__.py"
    file_path.parent.mkdir(parents=True)
    file_path.write_text("", encoding="utf-8")

    result = get_module_name(file_path, tmp_path)

    assert result == "repopilot"


def test_extract_from_import():
    source = "from utils import calculate_total"

    result = extract_imports(source)

    assert result == [
        {
            "module": "utils",
            "name": "calculate_total",
            "alias": None,
            "level": 0
        }
    ]


def test_extract_regular_import():
    source = "import utils"

    result = extract_imports(source)

    assert result == [
        {
            "module": "utils",
            "name": None,
            "alias": None,
            "level": 0
        }
    ]


def test_extract_aliased_import():
    source = "import pandas as pd"

    result = extract_imports(source)

    assert result == [
        {
            "module": "pandas",
            "name": None,
            "alias": "pd",
            "level": 0
        }
    ]


def test_no_imports():
    result = extract_imports("def hello():\n    pass")

    assert result == []


def test_resolve_function_import():
    imports = [
        {
            "module": "utils",
            "name": "calculate_total",
            "alias": None,
            "level": 0
        }
    ]

    function_index = {
        "utils": {
            "file": "utils.py",
            "functions": ["calculate_total", "calculate_tax"]
        }
    }

    result = resolve_imports(imports, function_index)

    assert result == [
        {
            "module": "utils",
            "name": "calculate_total",
            "alias": None,
            "target_module": "utils",
            "target_function": "calculate_total",
            "resolved": True
        }
    ]


def test_resolve_missing_function():
    imports = [
        {
            "module": "utils",
            "name": "unknown_function",
            "alias": None,
            "level": 0
        }
    ]

    function_index = {
        "utils": {
            "file": "utils.py",
            "functions": ["calculate_total"]
        }
    }

    result = resolve_imports(imports, function_index)

    assert result[0]["resolved"] is False


def test_resolve_missing_module():
    imports = [
        {
            "module": "database",
            "name": None,
            "alias": None,
            "level": 0
        }
    ]

    result = resolve_imports(imports, {})

    assert result[0]["resolved"] is False
