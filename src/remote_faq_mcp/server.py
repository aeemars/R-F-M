"""MCP server exposing the search_faq tool."""

from __future__ import annotations

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from remote_faq_mcp.search import FAQEntry, search_faqs

mcp = MCPServer(
    "Remote FAQ",
    instructions="Search the local FAQ dataset using keyword matching.",
)


@mcp.tool()
def search_faq(query: str) -> list[FAQEntry]:
    """Search the local FAQ dataset for entries matching all query keywords.

    Args:
        query: Non-empty search keywords matched case-insensitively against
            FAQ questions and answers.
    """
    try:
        return search_faqs(query)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc


def main() -> None:
    """Run the Remote FAQ MCP server over StreamableHTTP on localhost."""
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
        streamable_http_path="/mcp",
    )


if __name__ == "__main__":
    main()
