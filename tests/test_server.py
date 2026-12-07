"""In-process MCP tests for the search_faq tool."""

import pytest
from mcp import Client
from mcp.types import TextContent

from remote_faq_mcp.server import mcp


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with Client(mcp, raise_exceptions=True) as c:
        yield c


@pytest.mark.anyio
async def test_list_tools_exposes_search_faq(client: Client):
    tools_result = await client.list_tools()
    assert len(tools_result.tools) == 1

    tool = tools_result.tools[0]
    assert tool.name == "search_faq"
    assert "FAQ" in (tool.description or "")
    assert "query" in tool.input_schema["properties"]
    assert tool.input_schema["required"] == ["query"]


@pytest.mark.anyio
async def test_call_search_faq_returns_matching_entries(client: Client):
    result = await client.call_tool("search_faq", {"query": "API key"})
    assert result.is_error is False
    assert isinstance(result.content[0], TextContent)
    assert result.structured_content is not None

    matches = result.structured_content["result"]
    assert len(matches) > 0
    assert any(item["id"] == "faq-01" for item in matches)
    assert set(matches[0].keys()) == {"id", "category", "question", "answer"}


@pytest.mark.anyio
async def test_call_search_faq_no_matches_returns_empty_result(client: Client):
    result = await client.call_tool("search_faq", {"query": "nonexistent-topic-xyz"})
    assert result.is_error is False
    assert result.structured_content == {"result": []}


@pytest.mark.anyio
async def test_call_search_faq_empty_query_returns_tool_error():
    async with Client(mcp) as client:
        result = await client.call_tool("search_faq", {"query": "   "})
        assert result.is_error is True
        assert isinstance(result.content[0], TextContent)
        assert "empty" in result.content[0].text.lower()
