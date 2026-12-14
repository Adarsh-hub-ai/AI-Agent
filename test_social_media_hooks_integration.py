import os
import sys
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


TRANSCRIPT = (
    "Small daily improvements compound over time. Instead of waiting for a perfect "
    "plan, choose one useful action you can repeat each day. Track your progress "
    "weekly, learn from setbacks, and keep the habit manageable."
)


@unittest.skipUnless(os.getenv("OPENAI_API_KEY"), "OPENAI_API_KEY is required")
class SocialMediaHooksIntegrationTest(unittest.IsolatedAsyncioTestCase):
    async def test_mcp_social_media_hooks_generates_hooks(self):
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
                result = await session.call_tool(
                    "social_media_hooks",
                    arguments={"transcript": TRANSCRIPT},
                )

        self.assertFalse(result.is_error, result.content)
        structured = result.structured_content or {}
        hooks = structured.get("result", "")
        if not hooks:
            hooks = "\n".join(
                item.text for item in result.content if hasattr(item, "text")
            )

        self.assertTrue(hooks.strip(), "Social media hooks tool returned no hooks")
        print(f"\nGenerated social media hooks:\n{hooks}")


if __name__ == "__main__":
    unittest.main()
