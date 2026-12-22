import os

from dotenv import load_dotenv
from google import genai


def generate_answer(prompt: str, client=None) -> str:
    """Generate an answer using the Gemini API."""

    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    if client is None:
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY not found. Check your .env file."
            )

        client = genai.Client(api_key=api_key)

    model_name = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

    except Exception as exc:
        status_code = getattr(exc, "code", None)

        if status_code == 503 or (
            isinstance(status_code, int) and status_code >= 500
        ):
            message = "Gemini service is temporarily unavailable. Please retry."

        elif status_code == 429:
            message = "Gemini request limit or quota reached. Please try later."

        elif status_code in (401, 403):
            message = "Gemini authentication or permission error. Check API access."

        elif status_code == 404:
            message = "Gemini model not found. Check your GEMINI_MODEL setting."

        else:
            message = f"Gemini API request failed: {exc}"

        raise RuntimeError(message) from exc

    answer = response.text

    if not answer:
        raise RuntimeError("Gemini returned an empty response.")

    return answer.strip()