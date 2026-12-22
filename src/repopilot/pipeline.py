
from repopilot.llm_client import generate_answer
from repopilot.rag import build_rag_prompt
from repopilot.semantic_search import semantic_code_search


def ask_repository(
    query: str,
    embedding_model,
    index,
    metadata: list[dict],
    client=None,
    top_k: int = 5
) -> str:
    """Answer a developer's question about a repository."""

    # Step 1: Retrieve relevant code.
    search_results = semantic_code_search(
        query=query,
        model=embedding_model,
        index=index,
        metadata=metadata,
        top_k=top_k
    )

    # Step 2: Build the RAG prompt.
    prompt = build_rag_prompt(
        query=query,
        search_results=search_results
    )

    # Step 3: Generate the answer using the LLM.
    answer = generate_answer(
        prompt=prompt,
        client=client
    )

    return answer
