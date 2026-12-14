"""Binary sensor platform for the OpenWatt P1M5 integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import OpenWattDataUpdateCoordinator
from .entity import OpenWattEntity


@dataclass(frozen=True, kw_only=True)
class OpenWattBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describe an OpenWatt binary sensor."""

    json_key: str


BINARY_SENSOR_DESCRIPTIONS: tuple[OpenWattBinarySensorEntityDescription, ...] = (
    OpenWattBinarySensorEntityDescription(
        key="meter_connected",
        json_key="meter_connected",
        name="Meter connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
    OpenWattBinarySensorEntityDescription(
        key="cloud_connected",
        json_key="cloud_connected",
        name="Cloud connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    OpenWattBinarySensorEntityDescription(
        key="wifi_connected",
        json_key="wifi_connected",
        name="WiFi connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
    OpenWattBinarySensorEntityDescription(
        key="ap_mode",
        json_key="ap_mode",
        name="AP mode",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up OpenWatt binary sensors from a config entry."""
    runtime = hass.data[DOMAIN][entry.entry_id]
    coordinator: OpenWattDataUpdateCoordinator = runtime.coordinator

    async_add_entities(
        OpenWattBinarySensor(
            coordinator,
            runtime.device_info,
            runtime.device_id,
            description,
        )
        for description in BINARY_SENSOR_DESCRIPTIONS
    )


class OpenWattBinarySensor(OpenWattEntity, BinarySensorEntity):
    """Representation of an OpenWatt binary sensor."""

    entity_description: OpenWattBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: OpenWattDataUpdateCoordinator,
        device_info: Any,
        device_id: str,
        description: OpenWattBinarySensorEntityDescription,
    ) -> None:
        """Initialise the binary sensor."""
        super().__init__(coordinator, device_info, device_id, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return True if the binary sensor is on."""
        if self.coordinator.data is None:
            return None
        value = self.coordinator.data.state.get(self.entity_description.json_key)
        return bool(value) if value is not None else None
