"""Guided transport experiments for json_response and stateless_http."""

import httpx2
import pytest

from remote_faq_mcp.server import mcp

INIT_PAYLOAD = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-11-25",
        "capabilities": {},
        "clientInfo": {"name": "experiment-client", "version": "0.1.0"},
    },
}

HEADERS = {
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_default_streamable_http_uses_sse_and_session_id():
    app = mcp.streamable_http_app(json_response=False, stateless_http=False)
    async with app.router.lifespan_context(app):
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as http:
            resp = await http.post("/mcp", json=INIT_PAYLOAD, headers=HEADERS)
            assert resp.status_code == 200
            assert resp.headers["content-type"].startswith("text/event-stream")
            assert "mcp-session-id" in resp.headers


@pytest.mark.anyio
async def test_json_response_true_returns_application_json():
    app = mcp.streamable_http_app(json_response=True, stateless_http=False)
    async with app.router.lifespan_context(app):
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as http:
            resp = await http.post("/mcp", json=INIT_PAYLOAD, headers=HEADERS)
            assert resp.status_code == 200
            assert resp.headers["content-type"].startswith("application/json")
            body = resp.json()
            assert body["result"]["serverInfo"]["name"] == "Remote FAQ"


@pytest.mark.anyio
async def test_stateless_http_true_omits_session_id():
    app = mcp.streamable_http_app(json_response=False, stateless_http=True)
    async with app.router.lifespan_context(app):
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as http:
            resp = await http.post("/mcp", json=INIT_PAYLOAD, headers=HEADERS)
            assert resp.status_code == 200
            assert "mcp-session-id" not in resp.headers

            # A subsequent tools/call succeeds without any Mcp-Session-Id header
            call_payload = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "search_faq", "arguments": {"query": "API key"}},
            }
            call_resp = await http.post("/mcp", json=call_payload, headers=HEADERS)
            assert call_resp.status_code == 200
            assert "faq-01" in call_resp.text
