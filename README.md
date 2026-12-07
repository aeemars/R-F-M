# Remote FAQ MCP

A small Python-native **Model Context Protocol (MCP)** learning project demonstrating **StreamableHTTP** end to end using the official `mcp` Python SDK v2 (`MCPServer` and `Client`).

It exposes one read-only tool, `search_faq(query)`, backed by a local 10-entry JSON dataset (`data/faq.json`) using case-insensitive keyword matching (not semantic search).

## Project Layout

```text
├── data/faq.json                       # 10 local FAQ entries
├── src/remote_faq_mcp/
│   ├── search.py                       # Pure Python FAQ loader & keyword search
│   └── server.py                       # MCPServer, search_faq tool, & StreamableHTTP entrypoint
├── scripts/
│   └── observe_http.py                 # Minimal Client("http://127.0.0.1:8000/mcp") demo
└── tests/
    ├── test_search.py                  # Unit tests for pure search logic
    ├── test_server.py                  # In-process MCP tests using Client(mcp)
    └── test_transport_experiment.py    # json_response & stateless_http experiments
```

## Setup

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync
```

## Run the StreamableHTTP Server

Start the server bound to localhost (`127.0.0.1:8000`, endpoint `/mcp`):

```bash
uv run remote-faq-mcp
```

Optional transport flags for experimenting one setting at a time:
- `uv run remote-faq-mcp --json-response` — returns `application/json` instead of `text/event-stream` on `POST /mcp`.
- `uv run remote-faq-mcp --stateless-http` — disables `Mcp-Session-Id` tracking for per-request stateless handling.

## Connect with MCP Inspector or Python Client

### MCP Inspector
1. Launch Inspector in a second terminal:
   ```bash
   npx @modelcontextprotocol/inspector
   ```
2. Add/connect a server with:
   - **Transport**: Streamable HTTP
   - **URL**: `http://127.0.0.1:8000/mcp`
3. Open **Tools**, list tools to see `search_faq`, and call it with `{"query": "API key"}`.

*(Note: Opening `http://127.0.0.1:8000/` in a browser returns `404 Not Found` because the server only exposes `/mcp`.)*

### Python SDK `Client`
With the server running in Terminal 1, run:

```bash
uv run python scripts/observe_http.py
```

## FAQ Schema & Tool Contract

### Dataset Record (`data/faq.json`)
Each entry has four string fields:
- `id` — e.g. `"faq-01"`
- `category` — e.g. `"getting-started"`, `"security"`, `"billing"`, `"api"`, `"troubleshooting"`
- `question` — FAQ question text
- `answer` — FAQ answer text

### Tool: `search_faq(query: str)`
- **Input**: `{"query": "<non-empty search keywords>"}`
  - Empty or whitespace-only queries raise `ToolError`, returning `is_error=True` with `"Query must not be empty."`.
- **Output**: `CallToolResult` with `structured_content={"result": [...]}` (up to 5 matches by default, capped at 10).
  - Returns `{"result": []}` with `is_error=False` when no entries match.

## Tests

Run the full test suite:

```bash
uv run pytest -v
```

Or run individual layers:
- `uv run pytest tests/test_search.py -v` — pure search unit tests
- `uv run pytest tests/test_server.py -v` — in-process MCP tests (`Client(mcp)`)
- `uv run pytest tests/test_transport_experiment.py -v` — `json_response` & `stateless_http` tests

## Transport Concepts Demonstrated

- **StreamableHTTP vs. STDIO**: Runs as a standalone local HTTP service at `http://127.0.0.1:8000/mcp` rather than a subprocess communicating over `stdin`/`stdout`.
- **SDK v2 API**: Uses `from mcp.server import MCPServer` and passes HTTP options to `mcp.run(transport="streamable-http", ...)` / `mcp.streamable_http_app(...)` instead of the older SDK v1 `FastMCP` API.
- **SSE vs. JSON responses (`json_response`)**: Defaults to `text/event-stream` (supporting streaming/back-channels); `json_response=True` returns a single `application/json` body per `POST`.
- **Sessioned vs. Stateless (`stateless_http`)**: `stateless_http=True` omits `Mcp-Session-Id` for legacy (`2025-11-25`) session-based clients; `2026-07-28` requests are already sessionless by design.
