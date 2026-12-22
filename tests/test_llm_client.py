
import pytest

from repopilot.llm_client import generate_answer


class FakeResponse:
    text = "Authentication is handled in auth.py."


class FakeModels:

    def generate_content(self, model, contents):
        assert model == "gemini-3.8-flash"
        assert "authentication" in contents.lower()

        return FakeResponse()


class FakeClient:
    models = FakeModels()


def test_generate_answer():

    answer = generate_answer(
        "Where is authentication handled?",
        client=FakeClient()
    )

    assert answer == "Authentication is handled in auth.py."


def test_empty_prompt():

    with pytest.raises(ValueError):
        generate_answer("", client=FakeClient())


def test_api_error():

    class FailingModels:

        def generate_content(self, model, contents):
            raise RuntimeError("Connection failed")

    class FailingClient:
        models = FailingModels()

    with pytest.raises(RuntimeError):
        generate_answer(
            "Explain authentication",
            client=FailingClient()
        )
