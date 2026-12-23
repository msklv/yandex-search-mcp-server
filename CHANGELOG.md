# Changelog

All notable changes to this project follow [Semantic Versioning](https://semver.org/).
Releases are tagged `v<major>.<minor>.<patch>` and published to GHCR
(`ghcr.io/msklv/yandex-search-mcp-server:v<version>`).

## [1.3.4] - 2026-12-23

### Fixed
- Return the final generative answer as an object when Yandex wraps it in an array.
- Accept both JSON arrays and JSON Lines for partial generative answers.

### Added
- Opt-in live tests for all six MCP tools, including deferred search completion.
- Load live test credentials from a local .env file and exclude it from Docker builds.

## [1.3.3] - 2026-12-23

### Fixed
- Send region as a top-level string for both web search methods and omit it from image requests.
- Reject empty queries, conflicting filters and invalid image pagination before sending requests.
- Run blocking searches in worker threads and use YANDEX_MCP_PORT in the Docker health check.
- Retry a connection timeout once for searches and transient failures once for operation polling.

### Added
- Optional live tests for web and image search.

## [1.3.2] - Included in 1.3.3

### Changed
- Use Python 3.14 in Docker, unit tests and dependency audits.
- Pin MCP to 1.30.0 and install Docker dependencies from requirements.txt.

### Fixed
- Parse web and image search results even when all XML documents share one line.
- Allow additional HTTP Host names via YANDEX_MCP_ALLOWED_HOSTS for Docker networks.

## [1.3.1] - 2026-09-01

### Fixed
- `get_operation` polled operations on the wrong host (`searchapi.../v2/operations/{id}`
  returned 404). Operations live on `operation.api.cloud.yandex.net/operations/{id}`.
  Host is overridable via `OPERATION_API_BASE`.
- CI: unit tests now run as a `test` job and gate the GHCR `build-and-push` (no publish
  on broken code). `get_operation` covered for both the default and overridden host.

## [1.3.0] - 2026-09-01

### Added
- Multi-architecture Docker image: `linux/amd64` + `linux/arm64` (Apple Silicon / M-series).

### Changed
- Dockerfile OCI label `org.opencontainers.image.version` → `1.3.0`.

## [1.2.0] - 2026-09-01

### Fixed
- Reverted `mcp` to `1.29.1`. `mcp 2.x` renamed `FastMCP`→`MCPServer` and removed
  `mcp.server.fastmcp`, breaking the server; the Dependabot bump had also desynced
  `requirements.txt` (`2.1.1`) from the Dockerfile (`1.29.1`).
- `get_operation` tool: fixed infinite recursion — the tool name shadowed the imported
  `detail.get_operation`; now imported as `_get_operation`.

### Added
- Unit tests (`tests/`): request building, XML parsing, mocked-HTTP calls and MCP tool
  contracts for all search types (`test_detail.py`, `test_server.py`).

### Changed
- Dockerfile OCI label `org.opencontainers.image.version` → `1.2.0`.

## [1.1.0] - 2026-09-01

### Security
- Added CI security pipeline: CodeQL (static analysis), Trivy (CVE fs-scan),
  pip-audit (Python advisories) and Dependabot (weekly `pip` / `github-actions`).
- `requests` bumped `2.31.0` → `2.34.2` to close PYSEC-2026-1873 / 1872 / 2275.

## [1.0.0] - 2026-09-01

Initial release: StreamableHTTP MCP server for all Yandex Search API v2 search types.

### Added
- `web_search` — text search, synchronous (parsed `{responses:[{data,source}], count}`).
- `web_search_async` — text search, deferred; returns an Operation to poll.
- `get_operation` — poll a deferred search Operation.
- `gen_search` — generative answer (YandexGPT); requires `FOLDER_ID`.
- `image_search` — search images by a text description.
- `image_search_by_image` — search images by a given image (`url`/`data`/`id`).
- GitHub Actions → builds and pushes the image to GHCR (`latest`, `main`, `vN.N.N`, `sha-*`).
- Chinese-style `ensure_ascii=False` JSON output; Russian default
  (`SEARCH_TYPE_RU`, `LOCALIZATION_RU`, region `225`).
- Fork of [`yandex/yandex-search-mcp-server`](https://github.com/yandex/yandex-search-mcp-server),
  Apache-2.0, © 2025 YANDEX LLC.