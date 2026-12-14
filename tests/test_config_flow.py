"""Tests for the OpenWatt P1M5 config flow."""

from __future__ import annotations

from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.config_entries import SOURCE_USER, SOURCE_ZEROCONF, MockConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT

from custom_components.openwatt_p1m5.api import OpenWattApiError
from custom_components.openwatt_p1m5.const import CONF_POLL_INTERVAL, DOMAIN

SYSTEM_RESPONSE = {
    "firmware_version": "v1.0.48-rc1",
    "serial_number": "OpenWatt-P1A1B2C3",
    "device_id": "P1A1B2C3",
    "customer": "openwatt",
    "display_name": "OpenWatt",
    "fingerprint": "",
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations."""
    yield


async def test_user_flow_creates_entry(hass) -> None:
    """Test the manual flow creates a config entry."""
    with patch(
        "custom_components.openwatt_p1m5.config_flow.OpenWattApiClient.get_system",
        new=AsyncMock(return_value=SYSTEM_RESPONSE),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}
        )
        assert result["type"] == "form"
        assert result["step_id"] == "user"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_HOST: "192.168.1.50"}
        )

    assert result["type"] == "create_entry"
    assert result["title"] == "OpenWatt-P1A1B2C3"
    assert result["data"] == {CONF_HOST: "192.168.1.50", CONF_PORT: 80}
    assert result["options"] == {CONF_POLL_INTERVAL: 10}


async def test_user_flow_cannot_connect(hass) -> None:
    """Test the manual flow shows an error when the dongle is unreachable."""
    with patch(
        "custom_components.openwatt_p1m5.config_flow.OpenWattApiClient.get_system",
        side_effect=OpenWattApiError("boom"),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_HOST: "192.168.1.50"}
        )

    assert result["type"] == "form"
    assert result["errors"] == {"base": "cannot_connect"}


async def test_zeroconf_flow_creates_entry(hass) -> None:
    """Test the zeroconf flow creates an entry from discovery info."""
    discovery = Mock()
    discovery.host = "openwatt-p1a1b2c3.local."
    discovery.port = 80
    discovery.ip_address = ["192.168.1.50"]
    discovery.properties = {"device_id": "P1A1B2C3", "serial": "OpenWatt-P1A1B2C3"}

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_ZEROCONF}, data=discovery
    )

    assert result["type"] == "create_entry"
    assert result["title"] == "OpenWatt-P1A1B2C3"
    assert result["data"] == {CONF_HOST: "192.168.1.50", CONF_PORT: 80}


async def test_zeroconf_flow_already_configured(hass) -> None:
    """Test the zeroconf flow aborts when the device is already configured."""
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id="P1A1B2C3", data={CONF_HOST: "192.168.1.1"}
    )
    entry.add_to_hass(hass)

    discovery = Mock()
    discovery.host = "openwatt-p1a1b2c3.local."
    discovery.port = 80
    discovery.ip_address = ["192.168.1.50"]
    discovery.properties = {"device_id": "P1A1B2C3", "serial": "OpenWatt-P1A1B2C3"}

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_ZEROCONF}, data=discovery
    )

    assert result["type"] == "abort"
    assert result["reason"] == "already_configured"
