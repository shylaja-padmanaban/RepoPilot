
from repopilot.file_tracker import calculate_file_hash


def test_calculate_file_hash(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text("print('Hello')", encoding="utf-8")

    result = calculate_file_hash(file_path)

    assert isinstance(result, str)
    assert len(result) == 64


def test_same_content_produces_same_hash(tmp_path):
    file1 = tmp_path / "one.py"
    file2 = tmp_path / "two.py"

    file1.write_text("x = 10", encoding="utf-8")
    file2.write_text("x = 10", encoding="utf-8")

    assert calculate_file_hash(file1) == calculate_file_hash(file2)


def test_changed_content_produces_different_hash(tmp_path):
    file_path = tmp_path / "sample.py"

    file_path.write_text("x = 10", encoding="utf-8")
    first_hash = calculate_file_hash(file_path)

    file_path.write_text("x = 20", encoding="utf-8")
    second_hash = calculate_file_hash(file_path)

    assert first_hash != second_hash
