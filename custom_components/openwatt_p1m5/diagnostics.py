"""Diagnostics support for the OpenWatt P1M5 integration."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .api import OpenWattApiError
from .const import DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    runtime = hass.data[DOMAIN][entry.entry_id]
    client = runtime.client
    coordinator = runtime.coordinator

    diagnostics: dict[str, Any] = {
        "config_entry": dict(entry.data),
        "device_id": runtime.device_id,
        "system": runtime.system,
        "telemetry": coordinator.data.telemetry if coordinator.data else None,
        "state": coordinator.data.state if coordinator.data else None,
    }

    # Best-effort extras; never fail the diagnostics download on these.
    try:
        diagnostics["meter"] = await client.get_meter()
    except OpenWattApiError:
        diagnostics["meter"] = None

    try:
        diagnostics["raw_telegram"] = await client.get_raw_telegram()
    except OpenWattApiError:
        diagnostics["raw_telegram"] = None

    return diagnostics
