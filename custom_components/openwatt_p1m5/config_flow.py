"""Config flow for the OpenWatt P1M5 integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import OpenWattApiClient, OpenWattApiError
from .const import (
    CONF_POLL_INTERVAL,
    DEFAULT_POLL_INTERVAL,
    DEFAULT_PORT,
    DOMAIN,
    MIN_POLL_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)

try:  # pragma: no cover - depends on HA version
    from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
except ImportError:  # older Home Assistant
    try:
        from homeassistant.components.zeroconf import ZeroconfServiceInfo
    except ImportError:
        from homeassistant.components.zeroconf.models import (
            ZeroconfServiceInfo,  # type: ignore[no-redef]
        )


class OpenWattConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for OpenWatt P1M5."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialise the flow."""
        self._host: str | None = None
        self._port: int = DEFAULT_PORT
        self._device_id: str | None = None
        self._serial: str | None = None

    async def _async_fetch_system(self, host: str, port: int) -> dict[str, Any]:
        """Validate connectivity and return system info."""
        session = async_get_clientsession(self.hass)
        client = OpenWattApiClient(host, session, port)
        return await client.get_system()

    async def _async_create_entry(
        self, title: str, host: str, port: int, poll_interval: int
    ) -> ConfigFlowResult:
        """Create the config entry."""
        return self.async_create_entry(
            title=title,
            data={CONF_HOST: host, CONF_PORT: port},
            options={CONF_POLL_INTERVAL: poll_interval},
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial (manual) step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)
            poll_interval = user_input.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)

            try:
                system = await self._async_fetch_system(host, port)
            except OpenWattApiError:
                errors["base"] = "cannot_connect"
            else:
                device_id = system.get("device_id") or host
                serial = system.get("serial_number") or system.get("device_id") or host

                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return await self._async_create_entry(serial, host, port, poll_interval)

        data_schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default=self._host or vol.UNDEFINED): str,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT): cv.port,
                vol.Optional(
                    CONF_POLL_INTERVAL, default=DEFAULT_POLL_INTERVAL
                ): vol.All(vol.Coerce(int), vol.Range(min=MIN_POLL_INTERVAL)),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=data_schema, errors=errors
        )

    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> ConfigFlowResult:
        """Handle a zeroconf (_openwatt._tcp) discovery."""
        host = discovery_info.host.rstrip(".")
        ip_addresses = getattr(discovery_info, "ip_address", None) or []
        if ip_addresses:
            host = ip_addresses[0]

        properties = discovery_info.properties or {}
        device_id = str(properties.get("device_id", "")).strip()
        serial = str(properties.get("serial", "")).strip()
        port = discovery_info.port or DEFAULT_PORT

        if device_id:
            await self.async_set_unique_id(device_id)
            self._abort_if_unique_id_configured()

        if not device_id:
            # Advertised without a device_id; fall back to a prefilled manual form.
            self._host = host
            self._port = port
            return await self.async_step_user()

        return await self._async_create_entry(
            serial or device_id, host, port, DEFAULT_POLL_INTERVAL
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: Any) -> OptionsFlow:
        """Return the options flow."""
        return OpenWattOptionsFlow(config_entry)


class OpenWattOptionsFlow(OptionsFlow):
    """Handle options for OpenWatt P1M5."""

    def __init__(self, config_entry: Any) -> None:
        """Initialise the options flow."""
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_POLL_INTERVAL,
                        default=self._config_entry.options.get(
                            CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL
                        ),
                    ): vol.All(vol.Coerce(int), vol.Range(min=MIN_POLL_INTERVAL)),
                }
            ),
        )
