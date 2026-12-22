
import pytest

from repopilot.rag import build_rag_prompt


def test_build_rag_prompt():

    results = [
        {
            "chunk": {
                "name": "authenticate_user",
                "file": "auth.py",
                "source_code": "def authenticate_user(): return True"
            },
            "score": 0.95
        }
    ]

    prompt = build_rag_prompt(
        "Where is authentication handled?",
        results
    )

    assert "authenticate_user" in prompt
    assert "auth.py" in prompt
    assert "authentication handled" in prompt


def test_empty_query():

    with pytest.raises(ValueError):
        build_rag_prompt("", [])


def test_no_search_results():

    prompt = build_rag_prompt(
        "Explain authentication",
        []
    )

    assert "No relevant repository code was found" in prompt
