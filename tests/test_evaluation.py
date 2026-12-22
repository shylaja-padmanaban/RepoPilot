import pytest

from repopilot.evaluation import (
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_precision_at_k():
    retrieved = ["login", "send_email", "authenticate"]
    relevant = {"login", "authenticate"}

    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(2 / 3)


def test_recall_at_k():
    retrieved = ["login", "send_email", "authenticate"]
    relevant = {"login", "authenticate"}

    assert recall_at_k(retrieved, relevant, 3) == 1.0


def test_recall_at_k_partial():
    retrieved = ["login", "send_email"]
    relevant = {"login", "authenticate"}

    assert recall_at_k(retrieved, relevant, 2) == 0.5


def test_reciprocal_rank():
    retrieved = ["send_email", "authenticate", "login"]
    relevant = {"login", "authenticate"}

    assert reciprocal_rank(retrieved, relevant) == 0.5


def test_reciprocal_rank_no_relevant_result():
    retrieved = ["send_email", "register"]
    relevant = {"login"}

    assert reciprocal_rank(retrieved, relevant) == 0.0


def test_mean_reciprocal_rank():
    query_results = [
        (["login", "send_email"], {"login"}),
        (["send_email", "authenticate"], {"authenticate"}),
    ]

    assert mean_reciprocal_rank(query_results) == pytest.approx(0.75)


def test_precision_invalid_k():
    with pytest.raises(ValueError):
        precision_at_k(["login"], {"login"}, 0)


def test_recall_invalid_k():
    with pytest.raises(ValueError):
        recall_at_k(["login"], {"login"}, 0)


def test_empty_query_results():
    assert mean_reciprocal_rank([]) == 0.0


from repopilot.evaluation import (
    evaluate_retrieval,
    get_chunk_id,
)


def test_get_chunk_id():
    chunk = {
        "name": "calculate_total",
        "type": "function",
        "file": "utils.py",
        "start_line": 10
    }

    assert get_chunk_id(chunk) == (
        "utils.py::function::calculate_total::10"
    )


def test_evaluate_retrieval():
    results = [
        {
            "chunk": {
                "name": "login",
                "type": "function",
                "file": "auth.py",
                "start_line": 5
            },
            "score": 0.95
        },
        {
            "chunk": {
                "name": "send_email",
                "type": "function",
                "file": "email.py",
                "start_line": 10
            },
            "score": 0.80
        },
        {
            "chunk": {
                "name": "authenticate",
                "type": "function",
                "file": "auth.py",
                "start_line": 20
            },
            "score": 0.75
        }
    ]

    relevant = {
        "auth.py::function::login::5",
        "auth.py::function::authenticate::20"
    }

    metrics = evaluate_retrieval(
        results,
        relevant,
        k=3
    )

    assert metrics["precision"] == pytest.approx(2 / 3)
    assert metrics["recall"] == 1.0
    assert metrics["mrr"] == 1.0