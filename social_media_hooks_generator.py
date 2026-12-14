import os

from openai import OpenAI


def generate_social_media_hooks(transcript: str) -> str:
    """Generate social media hooks from a YouTube transcript using OpenAI."""
    if not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    client = OpenAI()
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-astra"),
        instructions=(
            "Write ten distinct, attention-grabbing opening hooks for social media "
            "content based on the transcript. Keep them accurate to the transcript "
            "and return only the numbered hooks."
        ),
        input=transcript,
    )
    return response.output_text.strip()
