"""Main MCP server entry point."""

import sys
from mcp.server.fastmcp import FastMCP

from .tools.browser_tools import register_browser_tools
from .tools.vision_tools import register_vision_tools
from .tools.runner_tools import register_runner_tools


# Create the FastMCP server
mcp = FastMCP(
    "gemini-ui-testing",
    instructions="Visual UI testing with Gemini vision and Playwright browser automation",
)

# Register all tool groups
register_browser_tools(mcp)
register_vision_tools(mcp)
register_runner_tools(mcp)


def main() -> None:
    """Run the MCP server."""
    # Log startup to stderr (not stdout, for MCP compliance)
    print("Starting Gemini UI Testing MCP server...", file=sys.stderr)
    mcp.run()


if __name__ == "__main__":
    main()
