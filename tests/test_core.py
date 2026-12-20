import httpx
import pytest
import respx

from bookstack_mcp.client import AuthenticationError, BookStackClient, NotFoundError
from bookstack_mcp.config import Settings
from bookstack_mcp.server import make_server


@pytest.fixture
def settings() -> Settings:
    return Settings(url="https://wiki.example", token_id="abc", token_secret="secret")


def test_config_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BOOKSTACK_URL", raising=False)
    with pytest.raises(ValueError, match="BOOKSTACK_URL"):
        Settings.from_env()


def test_config_read_only(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOOKSTACK_URL", "https://wiki.example")
    monkeypatch.setenv("BOOKSTACK_TOKEN_ID", "id")
    monkeypatch.setenv("BOOKSTACK_TOKEN_SECRET", "secret")
    monkeypatch.delenv("BOOKSTACK_READ_ONLY", raising=False)
    assert Settings.from_env().read_only


@pytest.mark.asyncio
@respx.mock
async def test_auth_failure(settings: Settings) -> None:
    respx.get("https://wiki.example/api/books").mock(return_value=httpx.Response(401))
    with pytest.raises(AuthenticationError):
        await BookStackClient(settings).list("books")


@pytest.mark.asyncio
@respx.mock
async def test_404(settings: Settings) -> None:
    respx.get("https://wiki.example/api/pages/5").mock(return_value=httpx.Response(404))
    with pytest.raises(NotFoundError):
        await BookStackClient(settings).request("GET", "pages/5")


@pytest.mark.asyncio
@respx.mock
async def test_retry_after(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    sleeps: list[float] = []

    async def sleep(value: float) -> None:
        sleeps.append(value)

    monkeypatch.setattr("bookstack_mcp.client.asyncio.sleep", sleep)
    route = respx.get("https://wiki.example/api/books").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "0"}),
            httpx.Response(200, json={"data": []}),
        ]
    )
    await BookStackClient(settings).list("books")
    assert route.call_count == 2 and sleeps == [0]


@pytest.mark.asyncio
@respx.mock
async def test_pagination(settings: Settings) -> None:
    route = respx.get("https://wiki.example/api/pages").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    await BookStackClient(settings).list("pages", page=3, count=10, book_id=7)
    assert route.calls[0].request.url.params["page"] == "3"
    assert route.calls[0].request.url.params["book_id"] == "7"


def test_read_only_registration(settings: Settings) -> None:
    assert "create_page" not in make_server(BookStackClient(settings), True)._tool_manager._tools
    assert "create_page" in make_server(BookStackClient(settings), False)._tool_manager._tools


@pytest.mark.asyncio
@respx.mock
async def test_page_slice(settings: Settings) -> None:
    respx.get("https://wiki.example/api/pages/1").mock(
        return_value=httpx.Response(200, json={"id": 1, "html": "abcdefghij"})
    )
    respx.get("https://wiki.example/api/pages/1/export/markdown").mock(
        return_value=httpx.Response(
            200, text="abcdefghij", headers={"content-type": "text/markdown"}
        )
    )
    result = await make_server(BookStackClient(settings), True)._tool_manager.call_tool(
        "get_page", {"page_id": 1, "offset": 3, "limit": 4}
    )
    assert "defg" in str(result)
    assert "content_truncated" in str(result)


@pytest.mark.asyncio
@respx.mock
async def test_create_page_payload(settings: Settings) -> None:
    route = respx.post("https://wiki.example/api/pages").mock(
        return_value=httpx.Response(200, json={"id": 9})
    )
    await make_server(BookStackClient(settings), False)._tool_manager.call_tool(
        "create_page", {"name": "New", "markdown": "# Hello", "book_id": 3}
    )
    assert route.calls[0].request.content == b'{"name":"New","markdown":"# Hello","book_id":3}'


@pytest.mark.asyncio
@respx.mock
async def test_append_payload(settings: Settings) -> None:
    respx.get("https://wiki.example/api/pages/4").mock(
        return_value=httpx.Response(200, json={"id": 4, "html": "<p>Existing</p>"})
    )
    respx.get("https://wiki.example/api/pages/4/export/markdown").mock(
        return_value=httpx.Response(200, text="Existing", headers={"content-type": "text/markdown"})
    )
    update = respx.put("https://wiki.example/api/pages/4").mock(
        return_value=httpx.Response(200, json={"id": 4})
    )
    await make_server(BookStackClient(settings), False)._tool_manager.call_tool(
        "append_to_page", {"page_id": 4, "markdown": "Added"}
    )
    assert b"Existing\\n\\nAdded" in update.calls[0].request.content


@pytest.mark.asyncio
@respx.mock
async def test_update_payload(settings: Settings) -> None:
    route = respx.put("https://wiki.example/api/pages/4").mock(
        return_value=httpx.Response(200, json={"id": 4})
    )
    await make_server(BookStackClient(settings), False)._tool_manager.call_tool(
        "update_page", {"page_id": 4, "name": "Renamed"}
    )
    assert b'"name":"Renamed"' in route.calls[0].request.content


@pytest.mark.asyncio
@respx.mock
async def test_search_endpoint(settings: Settings) -> None:
    route = respx.get("https://wiki.example/api/search").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    await make_server(BookStackClient(settings), True)._tool_manager.call_tool(
        "search", {"query": "policy"}
    )
    assert route.calls[0].request.url.params["query"] == "policy"


@pytest.mark.asyncio
@respx.mock
async def test_book_structure(settings: Settings) -> None:
    respx.get("https://wiki.example/api/books/2").mock(
        return_value=httpx.Response(200, json={"id": 2, "name": "Book"})
    )
    respx.get("https://wiki.example/api/chapters").mock(
        return_value=httpx.Response(200, json={"data": [{"id": 8}]})
    )
    respx.get("https://wiki.example/api/pages").mock(
        return_value=httpx.Response(200, json={"data": [{"id": 9}]})
    )
    result = await make_server(BookStackClient(settings), True)._tool_manager.call_tool(
        "get_book_structure", {"book_id": 2}
    )
    assert "Book" in str(result) and "chapters" in str(result)


@pytest.mark.asyncio
@respx.mock
async def test_api_error(settings: Settings) -> None:
    from bookstack_mcp.client import ApiError

    respx.get("https://wiki.example/api/books").mock(
        return_value=httpx.Response(400, text="bad request")
    )
    with pytest.raises(ApiError, match="HTTP 400"):
        await BookStackClient(settings).list("books")


def test_invalid_pagination(settings: Settings) -> None:
    with pytest.raises(ValueError):
        import asyncio

        asyncio.run(BookStackClient(settings).list("books", page=0))


@pytest.mark.asyncio
@respx.mock
async def test_server_5xx_retry(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    import bookstack_mcp.client as client_module

    delays: list[float] = []

    async def sleep(value: float) -> None:
        delays.append(value)

    monkeypatch.setattr(client_module.asyncio, "sleep", sleep)
    route = respx.get("https://wiki.example/api/books").mock(
        side_effect=[httpx.Response(503), httpx.Response(200, json={"data": []})]
    )
    await BookStackClient(settings).list("books")
    assert route.call_count == 2 and delays == [0.2]


@pytest.mark.asyncio
@respx.mock
async def test_retries_exhaust(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    from bookstack_mcp.client import ApiError

    async def no_wait(_: float) -> None:
        return None

    monkeypatch.setattr("bookstack_mcp.client.asyncio.sleep", no_wait)
    route = respx.get("https://wiki.example/api/books").mock(return_value=httpx.Response(503))
    with pytest.raises(ApiError, match="HTTP 503"):
        await BookStackClient(settings).list("books")
    assert route.call_count == 3


@pytest.mark.asyncio
async def test_external_client_not_closed(settings: Settings) -> None:
    transport = httpx.AsyncClient()
    client = BookStackClient(settings, client=transport)
    await client.close()
    assert not transport.is_closed
    await transport.aclose()


@pytest.mark.asyncio
@respx.mock
async def test_list_tool_pages(settings: Settings) -> None:
    route = respx.get("https://wiki.example/api/chapters").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    await make_server(BookStackClient(settings), True)._tool_manager.call_tool(
        "list_chapters", {"page": 2, "count": 5, "book_id": 6}
    )
    params = route.calls[0].request.url.params
    assert params["page"] == "2" and params["book_id"] == "6"


def test_path_and_scheme_validation() -> None:
    with pytest.raises(ValueError):
        Settings(url="https://wiki.example/sub", token_id="a", token_secret="b")
    with pytest.raises(ValueError):
        Settings(url="http://wiki.example", token_id="a", token_secret="b")


@pytest.mark.asyncio
async def test_check_command_missing_config(monkeypatch: pytest.MonkeyPatch) -> None:
    from bookstack_mcp.cli import check

    monkeypatch.delenv("BOOKSTACK_URL", raising=False)
    with pytest.raises(ValueError, match="BOOKSTACK_URL"):
        await check()


@pytest.mark.asyncio
@respx.mock
async def test_check_command_success(monkeypatch: pytest.MonkeyPatch) -> None:
    from bookstack_mcp.cli import check

    monkeypatch.setenv("BOOKSTACK_URL", "https://wiki.example")
    monkeypatch.setenv("BOOKSTACK_TOKEN_ID", "id")
    monkeypatch.setenv("BOOKSTACK_TOKEN_SECRET", "secret")
    respx.get("https://wiki.example/api/books").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    assert await check() == 0


@pytest.mark.asyncio
@respx.mock
async def test_retry_after_http_date(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    import bookstack_mcp.client as client_module

    delays: list[float] = []

    async def sleep(value: float) -> None:
        delays.append(value)

    monkeypatch.setattr(client_module.asyncio, "sleep", sleep)
    route = respx.get("https://wiki.example/api/books").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "Wed, 21 Oct 2015 07:28:00 GMT"}),
            httpx.Response(200, json={"data": []}),
        ]
    )
    await BookStackClient(settings).list("books")
    assert route.call_count == 2 and delays == [0.0]


@pytest.mark.asyncio
async def test_server_write_validation(settings: Settings) -> None:
    from mcp.server.fastmcp.exceptions import ToolError

    tool_manager = make_server(BookStackClient(settings), False)._tool_manager
    with pytest.raises(ToolError):
        await tool_manager.call_tool("create_page", {"name": "x", "markdown": "x"})
    with pytest.raises(ToolError):
        await tool_manager.call_tool("update_page", {"page_id": 1})


@pytest.mark.asyncio
@respx.mock
async def test_page_export_is_markdown(settings: Settings) -> None:
    respx.get("https://wiki.example/api/pages/1").mock(
        return_value=httpx.Response(200, json={"id": 1})
    )
    respx.get("https://wiki.example/api/pages/1/export/markdown").mock(
        return_value=httpx.Response(
            200, text="# Exported\n\nBody", headers={"content-type": "text/markdown"}
        )
    )
    result = await make_server(BookStackClient(settings), True)._tool_manager.call_tool(
        "get_page", {"page_id": 1}
    )
    assert "# Exported" in str(result)


def test_main_starts_server(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    import bookstack_mcp.cli as cli

    started: list[bool] = []

    class DummyServer:
        def run(self) -> None:
            started.append(True)

    monkeypatch.setattr(cli, "make_server", lambda client, read_only: DummyServer())
    monkeypatch.setattr(sys, "argv", ["bookstack-mcp"])
    monkeypatch.setenv("BOOKSTACK_URL", "https://wiki.example")
    monkeypatch.setenv("BOOKSTACK_TOKEN_ID", "id")
    monkeypatch.setenv("BOOKSTACK_TOKEN_SECRET", "secret")
    cli.main()
    assert started == [True]


def test_config_invalid_read_only_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOOKSTACK_URL", "https://wiki.example")
    monkeypatch.setenv("BOOKSTACK_TOKEN_ID", "id")
    monkeypatch.setenv("BOOKSTACK_TOKEN_SECRET", "secret")
    monkeypatch.setenv("BOOKSTACK_READ_ONLY", "sometimes")
    with pytest.raises(ValueError, match="BOOKSTACK_READ_ONLY"):
        Settings.from_env()
