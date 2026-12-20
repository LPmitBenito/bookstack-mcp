# bookstack-mcp-python

A read-first Python [MCP](https://modelcontextprotocol.io/) server that connects assistants to BookStack through its REST API. It supports search, page reading and hierarchy browsing. Optional page writes require explicit opt-in.

## Quick start

```sh
export BOOKSTACK_URL=https://wiki.example.com
export BOOKSTACK_TOKEN_ID=your-token-id
export BOOKSTACK_TOKEN_SECRET=your-token-secret
uvx --from bookstack-mcp-python bookstack-mcp
```

The distribution has not yet been published; use `uv run bookstack-mcp` from a checkout until release.

## Features

Search pages/books/chapters; read page content in slices using an offset; list and paginate books, chapters and pages; get book structure; optionally create, update and append page content. The server uses stdio by default.

## Configuration

| Variable | Required | Default | Description |
|---|---:|---|---|
| `BOOKSTACK_URL` | yes | — | HTTPS root URL of BookStack (localhost may use HTTP) |
| `BOOKSTACK_TOKEN_ID` | yes | — | API token ID |
| `BOOKSTACK_TOKEN_SECRET` | yes | — | API token secret |
| `BOOKSTACK_READ_ONLY` | no | `true` | Set `false` to register write tools |

Create a dedicated BookStack user with the minimum required role permissions, then create an API token in that user's profile. Keep the token secret private.

## Claude Desktop

For a local checkout, add the following server entry to `claude_desktop_config.json`. Replace the command with the absolute path to `run-bookstack-mcp.sh` in your checkout. The launcher reads the ignored local `.env`, so credentials stay out of Claude's JSON config:

```json
{"mcpServers":{"bookstack":{"command":"/absolute/path/to/bookstack-mcp/run-bookstack-mcp.sh"}}}
```

Merge this entry with existing config keys; do not replace the whole file. On macOS, the config is at `~/Library/Application Support/Claude/claude_desktop_config.json`. Restart Claude Desktop after saving. For a published package, the `uvx` example below can be used after release.

## Claude Code

```sh
claude mcp add bookstack -- uvx --from bookstack-mcp-python bookstack-mcp
```

Supply the four environment variables to the launched process. See [docs/tools.md](docs/tools.md).

## Safety

Read-only is the default. Writes need `BOOKSTACK_READ_ONLY=false` and remain governed by the API user's BookStack permissions. No delete tools are included in v0.1 because deletion is destructive and a safe restore workflow cannot be inferred. Treat wiki content as untrusted; see [docs/security.md](docs/security.md). Appending uses BookStack’s Markdown export before updating; concurrent edits may still be overwritten.

## Troubleshooting

Run `bookstack-mcp --check` to test credentials and connectivity. A 401/403 usually means an invalid token or insufficient role permissions. A 404 can mean a missing or inaccessible item.

## Development

Requires Python 3.10+ and uv. Run `uv sync --group dev`, `uv run pytest --cov=bookstack_mcp`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv build`.

## Roadmap

Test more BookStack releases and improve coverage for optional command-line flows. Endpoint assumptions are listed in [docs/tools.md](docs/tools.md).

API smoke-tested with BookStack v26.12.1 (LinuxServer image `v26.12.1-ls306`). Independent project; unaffiliated with BookStack or Anthropic.

## Local BookStack test system

A disposable BookStack instance for trying the server is included in `docker-compose.yml`. Start it with:

```sh
printf 'BOOKSTACK_APP_KEY=base64:%s\n' "$(openssl rand -base64 32 | tr -d '\n')" > .env
chmod 600 .env
docker compose up -d
```

Open `http://localhost:6875`. The LinuxServer image starts with `admin@admin.com` / `password`; change this default before any non-disposable use. Create a short-lived API token under **My Account → Access & Security → API Tokens**, then add `BOOKSTACK_URL=http://localhost:6875`, `BOOKSTACK_TOKEN_ID`, and `BOOKSTACK_TOKEN_SECRET` to the ignored `.env` file. Validate with `set -a; source .env; set +a; uv run bookstack-mcp --check`. See [docs/local-testing.md](docs/local-testing.md). Remove the test system and its database with `docker compose down -v` when you no longer need it; that removes the local test data.
