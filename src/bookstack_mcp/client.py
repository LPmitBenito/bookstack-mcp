"""Async BookStack client, error mapping, and retry policy."""

import asyncio
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, cast

import httpx

from .config import Settings


class BookStackError(RuntimeError):
    """Base API error."""


class AuthenticationError(BookStackError):
    """Token invalid or missing permissions."""


class NotFoundError(BookStackError):
    """Requested item was not found or is inaccessible."""


class ApiError(BookStackError):
    """Other API error."""


class BookStackClient:
    """Authenticated asynchronous client with bounded transient retries."""

    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        self.settings = settings
        self._client = client or httpx.AsyncClient(
            base_url=str(settings.url).rstrip("/") + "/api/",
            headers={
                "Authorization": f"Token {settings.token_id}:{settings.token_secret}",
                "Accept": "application/json",
            },
            timeout=20.0,
        )
        self._owns_client = client is None

    async def close(self) -> None:
        """Close internally owned HTTP resources."""
        if self._owns_client:
            await self._client.aclose()

    async def request(self, method: str, path: str, **kwargs: Any) -> Any:
        """Make a request, retrying transient failures at most twice."""
        for attempt in range(3):
            try:
                response = await self._client.request(method, path.lstrip("/"), **kwargs)
            except httpx.HTTPError as exc:
                if attempt == 2:
                    raise ApiError(f"Could not reach BookStack API: {type(exc).__name__}") from None
                await asyncio.sleep(0.2 * (2**attempt))
                continue
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < 2:
                    await asyncio.sleep(self._retry_delay(response, attempt))
                    continue
            if response.status_code in (401, 403):
                raise AuthenticationError(
                    "BookStack rejected the API token or permissions (401/403)."
                )
            if response.status_code == 404:
                raise NotFoundError(f"BookStack item not found: {path}")
            if response.is_error:
                raise ApiError(
                    f"BookStack API returned HTTP {response.status_code}: {response.text[:200]}"
                )
            if not response.content:
                return {}
            if "json" in response.headers.get("content-type", ""):
                return cast(dict[str, Any], response.json())
            return response.text
        raise ApiError("BookStack API request failed after retries")

    @staticmethod
    def _retry_delay(response: httpx.Response, attempt: int) -> float:
        value = response.headers.get("Retry-After", "")
        try:
            return min(10.0, max(0.0, float(value)))
        except ValueError:
            try:
                date = parsedate_to_datetime(value)
                if date.tzinfo is None:
                    date = date.replace(tzinfo=timezone.utc)
                return min(10.0, max(0.0, (date - datetime.now(timezone.utc)).total_seconds()))
            except (ValueError, TypeError, OverflowError):
                return float(0.2 * (2**attempt))

    async def list(
        self, resource: str, page: int = 1, count: int = 100, **filters: Any
    ) -> dict[str, Any]:
        """Return one validated collection page."""
        if page < 1 or not 1 <= count <= 500:
            raise ValueError("page must be positive and count must be between 1 and 500")
        result = await self.request(
            "GET",
            resource,
            params={
                "page": page,
                "count": count,
                **{key: value for key, value in filters.items() if value is not None},
            },
        )
        return cast(dict[str, Any], result)
