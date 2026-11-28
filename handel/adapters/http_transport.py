"""A minimal JSON-over-HTTP transport for adapters that talk to Handel's own self-hosted services.

Adapters depend on the ``JsonTransport`` protocol, so tests pass a fake and nothing in
the core needs an HTTP client. The default implementation imports ``httpx`` lazily; it is
installed with the ``selfhosted`` extra (``uv sync --extra selfhosted``).
"""

from __future__ import annotations

from typing import Any, Protocol


class JsonTransport(Protocol):
    async def post_json(
        self, url: str, payload: dict[str, Any], headers: dict[str, str] | None = None
    ) -> dict[str, Any]: ...


class TransportError(RuntimeError):
    pass


class HttpxTransport:
    def __init__(self, timeout_seconds: float = 60.0) -> None:
        self.timeout_seconds = timeout_seconds

    async def post_json(
        self, url: str, payload: dict[str, Any], headers: dict[str, str] | None = None
    ) -> dict[str, Any]:
        try:
            import httpx
        except ImportError as exc:
            raise TransportError(
                "install the selfhosted extra: uv sync --extra selfhosted"
            ) from exc
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(url, json=payload, headers=headers or {})
        if response.status_code >= 400:
            raise TransportError(f"{url} returned {response.status_code}")
        data: dict[str, Any] = response.json()
        return data
