"""Minimal SDK v2 Client script to observe StreamableHTTP calls against the running server."""

import json

import anyio
from mcp import Client


async def main() -> None:
    url = "http://127.0.0.1:8000/mcp"
    async with Client(url) as client:
        print("Connected to:", client.server_info.name)

        tools = await client.list_tools()
        print("Tools:", [tool.name for tool in tools.tools])

        print("\n--- 1. Successful search ('API key') ---")
        match_result = await client.call_tool("search_faq", {"query": "API key"})
        print("is_error:", match_result.is_error)
        print(json.dumps(match_result.structured_content, indent=2))

        print("\n--- 2. No-match search ('nonexistent-topic') ---")
        empty_result = await client.call_tool("search_faq", {"query": "nonexistent-topic"})
        print("is_error:", empty_result.is_error)
        print(json.dumps(empty_result.structured_content, indent=2))


if __name__ == "__main__":
    anyio.run(main)
