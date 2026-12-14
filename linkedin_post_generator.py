import os

from openai import OpenAI


def generate_linkedin_post(transcript: str) -> str:
    """Generate a LinkedIn post from a YouTube transcript using OpenAI."""
    if not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    client = OpenAI()
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-astra"),
        instructions=(
            "Turn the supplied YouTube transcript into a clear, engaging LinkedIn post. "
            "Keep the post faithful to the transcript, do not invent facts, and return "
            "only the post text."
        ),
        input=transcript,
    )
    return response.output_text.strip()
