"""Base entity for the OpenWatt P1M5 integration."""

from __future__ import annotations

from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import OpenWattDataUpdateCoordinator


class OpenWattEntity(CoordinatorEntity[OpenWattDataUpdateCoordinator]):
    """Common base class for all OpenWatt entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: OpenWattDataUpdateCoordinator,
        device_info: DeviceInfo,
        device_id: str,
        key: str,
    ) -> None:
        """Initialise the entity."""
        super().__init__(coordinator)
        self._attr_device_info = device_info
        self._attr_unique_id = f"{device_id}_{key}"
