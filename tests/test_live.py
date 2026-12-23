"""Opt-in integration tests through FastMCP and the real Yandex Search API."""
import asyncio
import base64
import json
import os
import time
from pathlib import Path
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

import pytest
from dotenv import dotenv_values

from server import mcp


def call(tool, **arguments):
    content, _ = asyncio.run(mcp.call_tool(tool, arguments))
    result = json.loads(content[0].text)
    if "error" in result:
        raise AssertionError(f"{tool} failed: {result['error']}")
    return result


def is_url(value):
    url = urlsplit(value)
    return url.scheme in ("https", "http") and bool(url.hostname)


pytestmark = pytest.mark.skipif(
    os.getenv("YANDEX_LIVE_TESTS") != "1", reason="live Yandex requests disabled"
)


@pytest.fixture(scope="module", autouse=True)
def credentials():
    config = dotenv_values(Path(__file__).resolve().parents[1] / ".env", interpolate=False)
    with pytest.MonkeyPatch.context() as env:
        for name, alias in [("SEARCH_API_KEY", "YANDEX_SEARCH_API_KEY"),
                            ("FOLDER_ID", "YANDEX_SEARCH_FOLDER_ID")]:
            if not (os.getenv(name) or os.getenv(alias)):
                value = config.get(name) or config.get(alias)
                if value:
                    env.setenv(name, value)
        if not (os.getenv("SEARCH_API_KEY") or os.getenv("YANDEX_SEARCH_API_KEY")):
            pytest.fail("Set SEARCH_API_KEY in .env or the environment", pytrace=False)
        yield


@pytest.fixture(scope="module")
def operation(credentials):
    return call("web_search_async", body={"query": "Москва", "limit": 1})


def test_web_search():
    result = call("web_search", body={"query": "Москва", "region": 213, "limit": 2})
    assert result["count"] == len(result["responses"])
    assert any(is_url(row["source"]) and row["data"].strip() for row in result["responses"])


def test_web_search_async(operation):
    assert operation["id"].strip()
    if "done" in operation:
        assert isinstance(operation["done"], bool)


def test_get_operation(operation):
    deadline = time.monotonic() + 300
    while True:
        result = call("get_operation", operation_id=operation["id"])
        assert result["id"] == operation["id"]
        if result.get("done") is True:
            break
        if time.monotonic() >= deadline:
            pytest.fail("Deferred search did not finish within 300 seconds")
        time.sleep(5)
    xml = base64.b64decode(result["response"]["rawData"], validate=True)
    assert any(is_url(doc.findtext("url", "")) for doc in ET.fromstring(xml).iter("doc"))


def test_gen_search():
    result = call("gen_search", body={"query": "В каком году был основан Санкт-Петербург?"})
    assert not result.get("isAnswerRejected")
    assert "1703" in result["message"]["content"]
    assert any(is_url(source["url"]) for source in result["sources"])


def test_image_search():
    result = call("image_search", body={"query": "Москва Кремль", "docs_on_page": 2})
    assert result["count"] == len(result["images"])
    assert any(is_url(image["url"]) for image in result["images"])


def test_image_search_by_image():
    result = call("image_search_by_image", body={
        "url": "https://upload.wikimedia.org/wikipedia/commons/3/3a/Cat03.jpg",
    })
    assert any(is_url(image["url"]) for image in result["images"])
