from pathlib import Path

from repopilot.repository_analyzer import analyze_repository


def test_analyze_repository_collects_metadata_from_nested_files(tmp_path):
    main_file = tmp_path / "main.py"
    main_file.write_text(
        "import os\n\ndef greet():\n    return 'hello'\n",
        encoding="utf-8",
    )

    pkg_dir = tmp_path / "pkg"
    pkg_dir.mkdir()
    helpers_file = pkg_dir / "helpers.py"
    helpers_file.write_text(
        "from math import sqrt\n\nclass Calculator:\n    def add(self, a, b):\n"
        "        return a + b\n",
        encoding="utf-8",
    )

    results = analyze_repository(tmp_path)

    expected = [
        {"file": "main.py", "type": "import", "name": "os", "line": 1},
        {"file": "main.py", "type": "function", "name": "greet", "line": 3},
        {
            "file": str(Path("pkg/helpers.py")),
            "type": "import",
            "name": "math",
            "line": 1,
        },
        {
            "file": str(Path("pkg/helpers.py")),
            "type": "class",
            "name": "Calculator",
            "line": 3,
        },
        {
            "file": str(Path("pkg/helpers.py")),
            "type": "function",
            "name": "add",
            "line": 4,
        },
    ]

    for record in expected:
        assert record in results
    assert len(results) == len(expected)


def test_analyze_repository_skips_ignored_directories(tmp_path):
    (tmp_path / "app.py").write_text("def run():\n    pass\n", encoding="utf-8")

    for ignored_name in (".venv", ".git", "__pycache__"):
        ignored_dir = tmp_path / ignored_name
        ignored_dir.mkdir()
        (ignored_dir / "ignored.py").write_text(
            "def should_not_appear():\n    pass\n",
            encoding="utf-8",
        )

    results = analyze_repository(tmp_path)

    assert results == [
        {"file": "app.py", "type": "function", "name": "run", "line": 1},
    ]


def test_analyze_repository_handles_syntax_errors_gracefully(tmp_path):
    (tmp_path / "broken.py").write_text("def broken(:\n    pass\n", encoding="utf-8")
    (tmp_path / "valid.py").write_text("def ok():\n    return 1\n", encoding="utf-8")

    results = analyze_repository(tmp_path)

    assert results == [
        {"file": "valid.py", "type": "function", "name": "ok", "line": 1},
    ]


def test_analyze_repository_handles_value_error_gracefully(tmp_path):
    (tmp_path / "null_bytes.py").write_text(
        "def bad():\n    pass\n\x00",
        encoding="utf-8",
    )
    (tmp_path / "valid.py").write_text("class Good:\n    pass\n", encoding="utf-8")

    results = analyze_repository(tmp_path)

    assert results == [
        {"file": "valid.py", "type": "class", "name": "Good", "line": 1},
    ]


def test_analyze_repository_skips_unreadable_files(tmp_path):
    (tmp_path / "invalid_utf8.py").write_bytes(b"\xff\xfe\x00invalid")
    (tmp_path / "valid.py").write_text("import sys\n", encoding="utf-8")

    results = analyze_repository(tmp_path)

    assert results == [
        {"file": "valid.py", "type": "import", "name": "sys", "line": 1},
    ]


def test_analyze_repository_empty_directory(tmp_path):
    assert analyze_repository(tmp_path) == []


def test_analyze_repository_accepts_string_root_path(tmp_path):
    (tmp_path / "sample.py").write_text("def hello():\n    pass\n", encoding="utf-8")

    results = analyze_repository(str(tmp_path))

    assert results == [
        {"file": "sample.py", "type": "function", "name": "hello", "line": 1},
    ]

