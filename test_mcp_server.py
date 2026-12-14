import sys
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPServerSmokeTest(unittest.IsolatedAsyncioTestCase):
    async def test_server_starts_and_lists_tools(self):
        server_path = Path(__file__).with_name("mcp_server.py")
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(server_path)],
        )

        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.list_tools()

        tool_names = {tool.name for tool in result.tools}
        self.assertEqual(
            tool_names,
            {"linkedin_post", "short_video_ideas", "social_media_hooks"},
        )


if __name__ == "__main__":
    unittest.main()
