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
