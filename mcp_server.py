from mcp.server import MCPServer
from linkedin_post_generator import generate_linkedin_post
from short_video_ideas_generator import generate_short_video_ideas
from social_media_hooks_generator import generate_social_media_hooks


mcp = MCPServer("AI_agent")


@mcp.tool()
def linkedin_post(transcript: str) -> str:
    """Create a LinkedIn post from a YouTube transcript."""
    return generate_linkedin_post(transcript)


@mcp.tool()
def short_video_ideas(transcript: str) -> str:
    """Generate short video ideas from a YouTube transcript."""
    return generate_short_video_ideas(transcript)


@mcp.tool()
def social_media_hooks(transcript: str) -> str:
    """Generate social media hooks from a YouTube transcript."""
    return generate_social_media_hooks(transcript)


if __name__ == "__main__":
    mcp.run()
