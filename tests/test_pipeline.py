
import numpy as np

from repopilot.pipeline import ask_repository
from repopilot.vector_store import create_vector_index


class FakeEmbeddingModel:

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        return np.array([[1.0, 0.0, 0.0]], dtype=np.float32)


class FakeResponse:
    text = "Authentication is handled by authenticate_user in auth.py."


class FakeModels:

    def generate_content(self, model, contents):
        assert "authenticate_user" in contents
        return FakeResponse()


class FakeClient:
    models = FakeModels()


def test_ask_repository():

    embedded_chunks = [
        {
            "chunk": {
                "name": "authenticate_user",
                "file": "auth.py",
                "source_code": "def authenticate_user(): return True"
            },
            "embedding": [0.9, 0.1, 0.0]
        },
        {
            "chunk": {
                "name": "send_email",
                "file": "email.py",
                "source_code": "def send_email(): pass"
            },
            "embedding": [0.0, 0.0, 1.0]
        }
    ]

    index, metadata = create_vector_index(embedded_chunks)

    answer = ask_repository(
        query="Where is authentication handled?",
        embedding_model=FakeEmbeddingModel(),
        index=index,
        metadata=metadata,
        client=FakeClient()
    )

    assert "authenticate_user" in answer
    assert "auth.py" in answer
