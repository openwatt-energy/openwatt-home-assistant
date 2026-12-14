"""Async REST client for the OpenWatt P1M5 dongle."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp

from .const import DEFAULT_PORT

_LOGGER = logging.getLogger(__name__)


class OpenWattApiError(Exception):
    """Raised when the dongle cannot be reached or returns an error."""


class OpenWattApiClient:
    """Thin async client around the P1M5 REST API."""

    def __init__(
        self,
        host: str,
        session: aiohttp.ClientSession,
        port: int = DEFAULT_PORT,
        request_timeout: float = 10.0,
    ) -> None:
        """Initialise the client."""
        self._host = host
        self._port = port
        self._session = session
        self._timeout = aiohttp.ClientTimeout(total=request_timeout)

    @property
    def base_url(self) -> str:
        """Return the base URL of the dongle."""
        return f"http://{self._host}:{self._port}"

    async def _get_json(self, path: str) -> Any:
        """Perform a GET request and decode the JSON response."""
        url = f"{self.base_url}{path}"
        try:
            async with self._session.get(url, timeout=self._timeout) as response:
                response.raise_for_status()
                return await response.json(content_type=None)
        except TimeoutError as err:
            raise OpenWattApiError(f"Timeout while fetching {path}") from err
        except aiohttp.ClientError as err:
            raise OpenWattApiError(f"Error while fetching {path}: {err}") from err

    async def get_data(self) -> dict[str, Any]:
        """Return the latest HA-compatible energy data (``/api/v1/data``)."""
        return await self._get_json("/api/v1/data")

    async def get_state(self) -> dict[str, Any]:
        """Return the connection state (``/api/state``)."""
        return await self._get_json("/api/state")

    async def get_system(self) -> dict[str, Any]:
        """Return system information (``/api/system``)."""
        return await self._get_json("/api/system")

    async def get_meter(self) -> dict[str, Any]:
        """Return the raw meter reading (``/api/meter``)."""
        return await self._get_json("/api/meter")

    async def get_raw_telegram(self) -> str:
        """Return the last raw DSMR telegram as plain text, or ``""``."""
        url = f"{self.base_url}/api/meter/raw"
        try:
            async with self._session.get(url, timeout=self._timeout) as response:
                if response.status == 404:
                    return ""
                response.raise_for_status()
                return await response.text()
        except TimeoutError as err:
            raise OpenWattApiError("Timeout while fetching /api/meter/raw") from err
        except aiohttp.ClientError as err:
            raise OpenWattApiError(f"Error while fetching /api/meter/raw: {err}") from err
