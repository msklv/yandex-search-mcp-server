"""Exercise the Streamable HTTP entrypoint without opening a socket."""
import runpy

import pytest
from mcp.server.fastmcp import FastMCP
from httpx import ASGITransport, AsyncClient

import server


@pytest.mark.parametrize("extra_hosts,expected", [("", 421), ("other, yandex-search-mcp", 200)])
@pytest.mark.anyio
async def test_http_hosts(monkeypatch, extra_hosts, expected):
    monkeypatch.setattr(server, "mcp", FastMCP("test"))
    monkeypatch.setenv("YANDEX_MCP_ALLOWED_HOSTS", extra_hosts)
    mcp = runpy.run_module("run_http")["mcp"]
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "clientInfo": {"name": "test", "version": "1"},
            "capabilities": {},
        },
    }
    app = mcp.streamable_http_app()
    async with app.router.lifespan_context(app), AsyncClient(
        transport=ASGITransport(app=app), base_url="http://localhost"
    ) as client:
        client.headers["Accept"] = "application/json, text/event-stream"
        for host, status in [
            ("example.invalid:8766", 421),
            ("yandex-search-mcp:8766", expected),
            ("127.0.0.1:8766", 200),
        ]:
            response = await client.post("/mcp", headers={"Host": host}, json=request)
            assert response.status_code == status
            if status == 200:
                assert response.headers["mcp-session-id"]
