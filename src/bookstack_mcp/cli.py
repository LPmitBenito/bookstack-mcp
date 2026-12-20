"""Command line entry point."""

import argparse
import asyncio
import sys

from .client import BookStackClient
from .config import Settings
from .server import make_server


async def check() -> int:
    settings = Settings.from_env()
    client = BookStackClient(settings)
    try:
        await client.list("books", count=1)
        print("BookStack connection and token check succeeded.")
        return 0
    finally:
        await client.close()


def main() -> None:
    parser = argparse.ArgumentParser(prog="bookstack-mcp")
    parser.add_argument(
        "--check", action="store_true", help="Test BookStack connection and credentials"
    )
    args = parser.parse_args()
    try:
        if args.check:
            raise SystemExit(asyncio.run(check()))
        settings = Settings.from_env()
        client = BookStackClient(settings)
        make_server(client, settings.read_only).run()
    except (ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
