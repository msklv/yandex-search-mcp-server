# Yandex Search MCP Server

[![Build and publish](https://github.com/msklv/yandex-search-mcp-server/actions/workflows/build-publish.yml/badge.svg)](https://github.com/msklv/yandex-search-mcp-server/actions/workflows/build-publish.yml)
[![Docker image](https://img.shields.io/badge/GHCR-amd64%20%7C%20arm64-2563eb)](https://github.com/msklv/yandex-search-mcp-server/pkgs/container/yandex-search-mcp-server)
[![License](https://img.shields.io/badge/license-Apache--2.0-475569)](LICENSE)

**Give your AI assistant access to Yandex web search, YandexGPT answers with sources, and image search.** Run one Docker container and connect any [MCP](https://modelcontextprotocol.io) client that supports Streamable HTTP. The Yandex API key stays on the server.

> “Find the Hermitage’s official site, summarize its history and show me photos.”

| 🔎 Find the official site | 💬 Summarize the history | 🖼️ Show photos |
| :--- | :--- | :--- |
| `web_search` | `gen_search` | `image_search` |
| Page titles and links | YandexGPT answer with sources | Image URLs and dimensions |

**Russian search by default** · **City-level ranking** · **Reverse image search** · **HTTP or stdio**

[Quick start](#quick-start) · [All six tools](#tools) · [Docker Compose](#docker-compose) · [Configuration](#configuration) · [Development](#development)

## Quick start

You'll need Docker and a [Yandex Search API v2](https://aistudio.yandex.ru/ru/docs/search-api/) key. Add your Yandex Cloud folder ID to enable YandexGPT answers.

### 1. Start the server

Create a private `.env` file in your working directory. Replace the placeholders and omit the second line if you only need web and image search.

```dotenv
SEARCH_API_KEY=your-api-key
FOLDER_ID=your-folder-id
```

```bash
docker run --rm --env-file .env -p 127.0.0.1:8766:8766 \
  ghcr.io/msklv/yandex-search-mcp-server:latest
```

### 2. Connect your assistant

Add a **Streamable HTTP** server named `yandex-search` in your MCP client. Set its URL to **`http://127.0.0.1:8766/mcp`**.

For clients that use `mcpServers` and `url`, merge this entry into your configuration.

```json
{
  "mcpServers": {
    "yandex-search": {
      "url": "http://127.0.0.1:8766/mcp"
    }
  }
}
```

### 3. Try a local search

Check that your client lists **six tools**, then ask your assistant to try this prompt.

> Используй Yandex Search, чтобы найти три мастерские по ремонту кофемашин в Москве. Дай ссылки на их сайты.

The assistant can call `web_search` with these arguments. Region `213` favors Moscow results.

```json
{
  "body": {
    "query": "ремонт кофемашин",
    "region": 213,
    "limit": 3
  }
}
```

Each result pairs a title or snippet (`data`) with its URL (`source`). The server parses Yandex's XML so your client can work with JSON directly.

## Tools

| Goal | MCP tool | What comes back |
| --- | --- | --- |
| Find pages for a specific region | `web_search` | `responses[]` with text and source URLs, plus `count` |
| Ask a question or follow up in context | `gen_search` | YandexGPT answer in `message.content`, plus `sources[]` and hints |
| Find images by description | `image_search` | Image URLs, titles and dimensions |
| Find similar images or pages using a photo | `image_search_by_image` | Matching images and source pages |
| Start a background web search | `web_search_async` | Operation `id` |
| Check a background search | `get_operation` | Status and, on success, base64-encoded XML in `response.rawData` |

<details>
<summary><strong>Tool arguments and examples</strong></summary>

Pass arguments inside `body` for every tool except `get_operation`. Tools return JSON as text.

**Web search** accepts a required `query` and three optional settings for both immediate and deferred searches.

| Setting | Default | Options |
| --- | --- | --- |
| `search_region` | `ru` | `ru`, `tr`, `com`, `kk`, `be`, `uz` |
| `region` | `225` (Russia) for `ru` | Numeric ranking region for `ru` or `tr` only. Use `213` for Moscow or `2` for Saint Petersburg. |
| `limit` | `5` | 1–20 result groups per page |

**Generative search** requires `FOLDER_ID`. Send a `query` or a conversation in `messages`. To narrow the search, specify one of `site`, `host` or `url`.

```json
{"body": {"query": "Когда был основан Эрмитаж?", "site": "hermitagemuseum.org"}}
```

**Image search** supports filters for size, orientation, color, format and site.

```json
{"body": {"query": "Эрмитаж зимой", "docs_on_page": 5}}
```

**Reverse image search** takes exactly one of `url`, base64 `data` or a Yandex image `id`.

```json
{"body": {"url": "https://upload.wikimedia.org/wikipedia/commons/3/3a/Cat03.jpg"}}
```

**Deferred search** starts with `web_search_async`. Pass its returned ID directly to `get_operation` and poll until `done` is true.

```json
{"operation_id": "replace-with-the-returned-id"}
```

</details>

## Docker Compose

If your MCP client runs in the same Compose network, use the service name as the hostname. This setup keeps the port internal to Docker.

```yaml
services:
  yandex-search:
    image: ghcr.io/msklv/yandex-search-mcp-server:latest
    env_file: .env
    environment:
      YANDEX_MCP_ALLOWED_HOSTS: yandex-search
```

Run `docker compose up -d yandex-search` and point the client at `http://yandex-search:8766/mcp`.

> [!IMPORTANT]
> The HTTP server has no built-in client authentication. Keep it on localhost or a trusted private network. Requests go to Yandex and may incur charges.

## Configuration

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `SEARCH_API_KEY` | **Required** | Authorizes requests to Yandex Search API |
| `FOLDER_ID` | Optional | **Required for `gen_search`** |
| `YANDEX_MCP_HOST` | `0.0.0.0` | HTTP bind address |
| `YANDEX_MCP_PORT` | `8766` | HTTP listening port |
| `YANDEX_MCP_ALLOWED_HOSTS` | Loopback only | Additional accepted HTTP hostnames, comma-separated without ports |

The [container image](https://github.com/msklv/yandex-search-mcp-server/pkgs/container/yandex-search-mcp-server) supports Linux on AMD64 and ARM64. Builds from `main` publish `:latest` and `:main`. Pin a published version tag for reproducible deployments.

## Development

<details>
<summary><strong>Run from source with Python 3.14 or build a local image</strong></summary>

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Export `SEARCH_API_KEY` and optionally `FOLDER_ID` in the process environment. The Python entry points do not load `.env` automatically.

| Transport | Command |
| --- | --- |
| Streamable HTTP on localhost | `YANDEX_MCP_HOST=127.0.0.1 python run_http.py` |
| stdio for a client that launches its own server | `python server.py` |

To build the Docker image locally, run these commands from the repository root.

```bash
docker build -t yandex-search-mcp-server .
docker run --rm --env-file .env -p 127.0.0.1:8766:8766 yandex-search-mcp-server
```

</details>

<details>
<summary><strong>Run offline or live tests</strong></summary>

The default suite runs offline in the Python environment above.

```bash
python -m pip install pytest
python -m pytest -q
```

Live tests call all six tools in process and send **potentially billable requests** to Yandex. Set both credentials in the environment or a private `.env` at the repository root. Environment variables take priority.

```bash
YANDEX_LIVE_TESTS=1 python -m pytest -v tests/test_live.py
```

No Docker daemon or running server is needed. The deferred tests share one operation and poll for up to five minutes. Reverse image search uses a public Wikimedia Commons image. To run just one test, use a path such as `tests/test_live.py::test_gen_search`.

</details>

## Origin and license

This independent fork of [yandex/yandex-search-mcp-server](https://github.com/yandex/yandex-search-mcp-server) adds Streamable HTTP, a published Docker image, image search and deferred web search. It is not an official Yandex product or endorsed by Yandex.

[Apache-2.0](LICENSE) · Derived files (`server.py`, `detail.py`) © 2025 YANDEX LLC · Fork additions by **msklv**.
