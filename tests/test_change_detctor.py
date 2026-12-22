
from repopilot.change_detector import detect_changes


def test_detect_added_file(tmp_path):
    (tmp_path / "main.py").write_text("print('Hello')")

    result = detect_changes(tmp_path, {})

    assert result["added"] == ["main.py"]


def test_detect_modified_file(tmp_path):
    file_path = tmp_path / "main.py"
    file_path.write_text("print('Hello')")

    previous_hashes = {"main.py": "old_hash"}

    result = detect_changes(tmp_path, previous_hashes)

    assert result["modified"] == ["main.py"]


def test_detect_unchanged_file(tmp_path):
    file_path = tmp_path / "main.py"
    file_path.write_text("print('Hello')")

    from repopilot.file_tracker import calculate_file_hash

    previous_hashes = {
        "main.py": calculate_file_hash(file_path)
    }

    result = detect_changes(tmp_path, previous_hashes)

    assert result["unchanged"] == ["main.py"]


def test_detect_deleted_file(tmp_path):
    previous_hashes = {"deleted.py": "old_hash"}

    result = detect_changes(tmp_path, previous_hashes)

    assert result["deleted"] == ["deleted.py"]


def test_detect_multiple_changes(tmp_path):
    (tmp_path / "new.py").write_text("x = 10")
    (tmp_path / "modified.py").write_text("x = 20")
    (tmp_path / "same.py").write_text("x = 30")

    from repopilot.file_tracker import calculate_file_hash

    previous_hashes = {
        "modified.py": "old_hash",
        "same.py": calculate_file_hash(tmp_path / "same.py"),
        "deleted.py": "old_hash"
    }

    result = detect_changes(tmp_path, previous_hashes)

    assert result["added"] == ["new.py"]
    assert result["modified"] == ["modified.py"]
    assert result["unchanged"] == ["same.py"]
    assert result["deleted"] == ["deleted.py"]
