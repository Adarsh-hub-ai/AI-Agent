import os

from openai import OpenAI


def generate_short_video_ideas(transcript: str) -> str:
    """Generate short video ideas from a YouTube transcript using OpenAI."""
    if not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    client = OpenAI()
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-astra"),
        instructions=(
            "Create five distinct short-form video ideas based on the transcript. "
            "For each idea, include a concise title and opening hook. "
            "Stay faithful to the transcript and return only the ideas."
        ),
        input=transcript,
    )
    return response.output_text.strip()
