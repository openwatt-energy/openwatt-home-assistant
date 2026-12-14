"""Constants for the OpenWatt P1M5 integration."""

from __future__ import annotations

from typing import Final

from homeassistant.const import Platform

DOMAIN: Final = "openwatt_p1m5"

CONF_HOST: Final = "host"
CONF_PORT: Final = "port"
CONF_POLL_INTERVAL: Final = "poll_interval"

DEFAULT_PORT: Final = 80
DEFAULT_POLL_INTERVAL: Final = 10
MIN_POLL_INTERVAL: Final = 5

PLATFORMS: Final[list[Platform]] = [Platform.SENSOR, Platform.BINARY_SENSOR]

# mDNS service type advertised by the firmware (src/main.cpp, `_openwatt._tcp`).
ZEROCONF_TYPE: Final = "_openwatt._tcp.local."

MANUFACTURER: Final = "OpenWatt"
MODEL: Final = "P1M5"

__version__: Final = "0.1.0"
