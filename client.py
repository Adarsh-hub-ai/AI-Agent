
import asyncio
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import json

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI


MAX_AUDIO_SIZE = 25 * 1024 * 1024


def transcribe_video(video_path: str | Path) -> str:
    """Extract audio from a video and transcribe it with OpenAI."""
    video_path = Path(video_path)
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise RuntimeError("FFmpeg is required. Install FFmpeg and add it to PATH.")

    with tempfile.TemporaryDirectory() as temp_dir:
        audio_path = Path(temp_dir) / "audio.mp3"
        subprocess.run(
            [
                ffmpeg,
                "-i",
                str(video_path),
                "-vn",
                "-ac",
                "1",
                "-b:a",
                "32k",
                "-y",
                str(audio_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )

        if audio_path.stat().st_size > MAX_AUDIO_SIZE:
            raise ValueError("Extracted audio exceeds OpenAI's 25 MB upload limit.")

        client = OpenAI()
        with audio_path.open("rb") as audio_file:
            result = client.audio.transcriptions.create(
                model=os.getenv("OPENAI_TRANSCRIPTION_MODEL", "gpt-transcribe"),
                file=audio_file,
            )
        return result.text



async def ask_openai_with_mcp_tools(transcript: str) -> None:
    """Send the transcript and discovered MCP tool definitions to OpenAI."""
    server_path = Path(__file__).with_name("mcp_server.py")
    server_env = {"OPENAI_API_KEY": os.environ["OPENAI_API_KEY"]}
    if "OPENAI_MODEL" in os.environ:
        server_env["OPENAI_MODEL"] = os.environ["OPENAI_MODEL"]

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)],
        env=server_env,
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            mcp_tools = await session.list_tools()
            llm_tools = [
                {
                    "type": "function",
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema,
                }
                for tool in mcp_tools.tools
            ]

            client = OpenAI()
            model = os.getenv("OPENAI_MODEL", "gpt-6.2-astra")
            response = client.responses.create(
                model=model,
                instructions=(
                    "From the transcript, create a LinkedIn post, short video ideas, "
                    "and social media hooks. Call each matching tool once."
                ),
                input=transcript,
                tools= llm_tools,
                tool_choice="required",
            )

            while True:

                tool_results = []

                tool_call = [
                    item for item in response.output if item.type == "function_call"
                ]

                if not tool_call:
                    print(response.output_text)
                    break

                for tool in tool_call:
                    arguments = json.loads(tool.arguments)

                    result = await session.call_tool(
                        tool.name,
                        arguments= arguments
                    )

                    output = result.structured_content or [
                        item.text for item in result.content if hasattr(item, "text")
                    ]

                    tool_results.append({
                        "type": "function_call_output",
                        "call_id": tool.call_id,
                        "output": json.dumps(output),
                    })

                response = client.responses.create(
                    model=model,
                    input=tool_results,
                    previous_response_id=response.id,
                    tools=llm_tools,
                    tool_choice="auto",
                )


                




                
               
                    


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Transcribe a video file with OpenAI.")
    parser.add_argument("video_path", help="Path to the video file")
    args = parser.parse_args()
    transcript = transcribe_video(args.video_path)
    asyncio.run(ask_openai_with_mcp_tools(transcript))
