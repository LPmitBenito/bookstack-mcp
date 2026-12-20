#!/bin/sh
set -eu
PROJECT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$PROJECT_DIR"
set -a
. "$PROJECT_DIR/.env"
set +a
exec "$PROJECT_DIR/.venv/bin/bookstack-mcp" "$@"
