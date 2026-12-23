"""Opt-in smoke tests using real, potentially billable Yandex requests."""
import asyncio
import json
import os

import pytest

import server

pytestmark = pytest.mark.skipif(
    os.getenv("YANDEX_LIVE_TESTS") != "1", reason="live Yandex requests disabled"
)


@pytest.mark.parametrize("tool,options,field", [
    (server.web_search, {"region": 213, "limit": 1}, "responses"),
    (server.image_search, {"docs_on_page": 1}, "images"),
])
def test_live_search(tool, options, field):
    result = json.loads(asyncio.run(tool({"query": "Москва", **options})))
    assert "error" not in result, result.get("error")
    assert result["count"] == len(result[field]) > 0
