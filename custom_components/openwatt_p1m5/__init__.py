"""The OpenWatt P1M5 integration."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity import DeviceInfo

from .api import OpenWattApiClient, OpenWattApiError
from .const import (
    CONF_POLL_INTERVAL,
    DEFAULT_POLL_INTERVAL,
    DEFAULT_PORT,
    DOMAIN,
    MANUFACTURER,
    MODEL,
    PLATFORMS,
)
from .coordinator import OpenWattDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)


@dataclass
class OpenWattRuntimeData:
    """Container for objects shared across platforms."""

    client: OpenWattApiClient
    coordinator: OpenWattDataUpdateCoordinator
    device_info: DeviceInfo
    device_id: str
    system: dict[str, Any]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up OpenWatt P1M5 from a config entry."""
    host: str = entry.data[CONF_HOST]
    port: int = entry.data.get(CONF_PORT, DEFAULT_PORT)
    poll_interval: int = entry.options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)

    session = async_get_clientsession(hass)
    client = OpenWattApiClient(host, session, port)

    coordinator = OpenWattDataUpdateCoordinator(hass, client, poll_interval)
    await coordinator.async_config_entry_first_refresh()

    # System info (firmware version, serial, device id) is fetched once for the
    # device registry. A failure here is non-fatal; entities still work.
    system: dict[str, Any] = {}
    try:
        system = await client.get_system()
    except OpenWattApiError:
        _LOGGER.warning("Could not fetch system info from %s", client.base_url, exc_info=True)

    device_id: str = entry.unique_id or entry.entry_id
    serial: str = system.get("serial_number") or system.get("device_id") or device_id
    firmware: str = system.get("firmware_version") or ""

    device_info = DeviceInfo(
        identifiers={(DOMAIN, device_id)},
        name=serial,
        manufacturer=MANUFACTURER,
        model=MODEL,
        sw_version=firmware or None,
        configuration_url=client.base_url,
    )

    runtime = OpenWattRuntimeData(
        client=client,
        coordinator=coordinator,
        device_info=device_info,
        device_id=device_id,
        system=system,
    )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = runtime

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options updates by reloading the entry."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
