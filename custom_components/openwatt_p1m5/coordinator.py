"""DataUpdateCoordinator for the OpenWatt P1M5 integration."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import OpenWattApiClient, OpenWattApiError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@dataclass
class OpenWattData:
    """Latest data fetched from the dongle."""

    telemetry: dict[str, Any]  # GET /api/v1/data
    state: dict[str, Any]  # GET /api/state


class OpenWattDataUpdateCoordinator(DataUpdateCoordinator[OpenWattData]):
    """Fetch data from the P1M5 dongle on an interval."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: OpenWattApiClient,
        poll_interval: int,
    ) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} ({client.base_url})",
            update_interval=timedelta(seconds=poll_interval),
        )
        self.client = client

    async def _async_update_data(self) -> OpenWattData:
        """Fetch the latest telemetry and connection state."""
        try:
            telemetry = await self.client.get_data()
            state = await self.client.get_state()
        except OpenWattApiError as err:
            raise UpdateFailed(f"Error communicating with the P1M5 dongle: {err}") from err

        return OpenWattData(telemetry=telemetry, state=state)
