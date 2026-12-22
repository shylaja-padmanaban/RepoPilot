
def build_rag_prompt(query: str, search_results: list[dict]) -> str:
    """Build an LLM prompt using retrieved repository code."""

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if not search_results:
        return (
            "You are an AI software engineering assistant.\n"
            "No relevant repository code was found.\n"
            f"Developer Question: {query}\n"
            "Explain that there is insufficient repository context."
        )

    context_parts = []

    for result in search_results:
        chunk = result["chunk"]

        file_name = chunk.get("file", "Unknown file")
        function_name = chunk.get("name", "Unknown symbol")
        code = chunk.get("source_code", "")

        context = (
            f"File: {file_name}\n"
            f"Function/Class: {function_name}\n"
            f"Code:\n{code}"
        )

        context_parts.append(context)

    repository_context = "\n\n".join(context_parts)

    prompt = f"""
You are an AI software engineering assistant.

Answer the developer's question using only the
provided repository context.

Repository Context:
{repository_context}

Developer Question:
{query}

Instructions:
- Explain using the retrieved code.
- Mention relevant file and function names.
- Do not invent information.
- If the context is insufficient, say so.
"""

    return prompt.strip()
