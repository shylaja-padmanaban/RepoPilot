
from repopilot.chunking import chunk_repository


def test_chunk_repository(tmp_path):
    source = """
def calculate_total(price, quantity):
    return price * quantity


class ShoppingCart:
    def checkout(self):
        print("Checkout")
"""

    (tmp_path / "sample.py").write_text(source, encoding="utf-8")

    chunks = chunk_repository(tmp_path)

    assert len(chunks) == 2
    assert chunks[0]["name"] == "calculate_total"
    assert chunks[0]["type"] == "function"
    assert chunks[1]["name"] == "ShoppingCart"
    assert chunks[1]["type"] == "class"


def test_empty_repository(tmp_path):
    chunks = chunk_repository(tmp_path)

    assert chunks == []
