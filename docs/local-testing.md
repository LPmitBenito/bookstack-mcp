# Local BookStack test system

This setup uses the LinuxServer BookStack and MariaDB images. It is intended for disposable local testing.

1. Generate a local Laravel application key and start the services:

   ```sh
   printf 'BOOKSTACK_APP_KEY=base64:%s\n' "$(openssl rand -base64 32 | tr -d '\n')" > .env
   chmod 600 .env
   docker compose up -d
   ```

2. Visit `http://localhost:6875`. The image's initial login is `admin@admin.com` / `password`. This is a known development default; change it before using the instance beyond disposable tests.
3. In **My Account → Access & Security → API Tokens**, create a token with a short expiry. Store it only in the ignored local `.env` file. Add `BOOKSTACK_URL=http://localhost:6875`, `BOOKSTACK_TOKEN_ID=...`, `BOOKSTACK_TOKEN_SECRET=...`, and `BOOKSTACK_READ_ONLY=true`.
4. Check connection with `set -a; source .env; set +a; uv run bookstack-mcp --check`.
5. For write smoke tests, create a local book in BookStack, temporarily set `BOOKSTACK_READ_ONLY=false`, and run the MCP server through an MCP client. The server token's BookStack permissions still apply.

The Compose database volume preserves local data between restarts. `docker compose down` stops services but keeps the volume. `docker compose down -v` also removes the test database and all test content.

## Claude Desktop

Use the local launcher so credentials stay in `.env`, not in Claude's configuration file. Merge this server entry into `~/Library/Application Support/Claude/claude_desktop_config.json`, keeping any existing keys:

```json
{"mcpServers":{"bookstack":{"command":"/absolute/path/to/bookstack-mcp/run-bookstack-mcp.sh"}}}
```

Replace the example path with the absolute path to `run-bookstack-mcp.sh` in your checkout. Restart Claude Desktop, then start a new chat and ask it to search for a test page. The launcher loads `BOOKSTACK_READ_ONLY=true`, so Claude receives read tools only.
