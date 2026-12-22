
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


@pytest.mark.parametrize(
    ("status_code", "expected_message"),
    [
        (503, "temporarily unavailable"),
        (429, "quota reached"),
        (401, "authentication or permission error"),
        (403, "authentication or permission error"),
        (404, "model not found"),
    ],
)
def test_api_error_status_codes(status_code, expected_message):

    class FailingModels:

        def generate_content(self, model, contents):
            error = Exception("Simulated API failure")
            error.code = status_code
            raise error

    class FailingClient:
        models = FailingModels()

    with pytest.raises(RuntimeError) as error:
        generate_answer(
            "Explain authentication",
            client=FailingClient()
        )

    assert expected_message in str(error.value)
