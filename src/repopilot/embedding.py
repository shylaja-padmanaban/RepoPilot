
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_embedding_model():
    """Load the pre-trained sentence transformer model."""

    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(
    chunks: list[dict],
    model
) -> list[dict]:
    """Generate vector embeddings for repository code chunks."""

    if not chunks:
        return []

    code_texts = [
        chunk["source_code"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        code_texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return [
        {
            "chunk": chunk,
            "embedding": embedding
        }
        for chunk, embedding in zip(chunks, embeddings)
    ]
