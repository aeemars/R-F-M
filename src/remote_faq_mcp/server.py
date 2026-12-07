"""MCP server exposing the search_faq tool."""

from __future__ import annotations

import argparse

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
    parser = argparse.ArgumentParser(description="Run the Remote FAQ MCP server.")
    parser.add_argument(
        "--json-response",
        action="store_true",
        help="Return application/json instead of text/event-stream for POST /mcp.",
    )
    parser.add_argument(
        "--stateless-http",
        action="store_true",
        help="Disable Mcp-Session-Id session tracking for per-request stateless mode.",
    )
    args = parser.parse_args()

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
        streamable_http_path="/mcp",
        json_response=args.json_response,
        stateless_http=args.stateless_http,
    )


if __name__ == "__main__":
    main()
