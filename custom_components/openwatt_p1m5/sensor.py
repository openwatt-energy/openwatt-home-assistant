"""Sensor platform for the OpenWatt P1M5 integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType

from .const import DOMAIN
from .coordinator import OpenWattDataUpdateCoordinator
from .entity import OpenWattEntity


@dataclass(frozen=True, kw_only=True)
class OpenWattSensorEntityDescription(SensorEntityDescription):
    """Describe an OpenWatt sensor."""

    json_key: str
    optional: bool = False


def _energy(key: str, name: str, optional: bool = False) -> OpenWattSensorEntityDescription:
    """Build a total-increasing energy sensor description."""
    return OpenWattSensorEntityDescription(
        key=key,
        json_key=key,
        name=name,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        optional=optional,
    )


def _power(key: str, name: str) -> OpenWattSensorEntityDescription:
    """Build a measurement power sensor description."""
    return OpenWattSensorEntityDescription(
        key=key,
        json_key=key,
        name=name,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
    )


SENSOR_DESCRIPTIONS: tuple[OpenWattSensorEntityDescription, ...] = (
    # Energy import
    _energy("total_power_import_kwh", "Total energy import"),
    _energy("total_power_import_t1_kwh", "Energy import tariff 1"),
    _energy("total_power_import_t2_kwh", "Energy import tariff 2"),
    _energy("total_power_import_t3_kwh", "Energy import tariff 3", optional=True),
    _energy("total_power_import_t4_kwh", "Energy import tariff 4", optional=True),
    _energy("total_power_import_t5_kwh", "Energy import tariff 5", optional=True),
    # Energy export
    _energy("total_power_export_kwh", "Total energy export"),
    _energy("total_power_export_t1_kwh", "Energy export tariff 1"),
    _energy("total_power_export_t2_kwh", "Energy export tariff 2"),
    _energy("total_power_export_t3_kwh", "Energy export tariff 3", optional=True),
    _energy("total_power_export_t4_kwh", "Energy export tariff 4", optional=True),
    _energy("total_power_export_t5_kwh", "Energy export tariff 5", optional=True),
    # Power
    _power("active_power_w", "Power"),
    _power("active_power_l1_w", "Power phase 1"),
    _power("active_power_l2_w", "Power phase 2"),
    _power("active_power_l3_w", "Power phase 3"),
    _power("active_power_average_w", "Average power"),
    _power("monthly_power_peak_w", "Monthly power peak"),
    # Voltage
    OpenWattSensorEntityDescription(
        key="active_voltage_l1_v",
        json_key="active_voltage_l1_v",
        name="Voltage phase 1",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
    ),
    OpenWattSensorEntityDescription(
        key="active_voltage_l2_v",
        json_key="active_voltage_l2_v",
        name="Voltage phase 2",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
    ),
    OpenWattSensorEntityDescription(
        key="active_voltage_l3_v",
        json_key="active_voltage_l3_v",
        name="Voltage phase 3",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
    ),
    # Current
    OpenWattSensorEntityDescription(
        key="active_current_l1_a",
        json_key="active_current_l1_a",
        name="Current phase 1",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
    ),
    OpenWattSensorEntityDescription(
        key="active_current_l2_a",
        json_key="active_current_l2_a",
        name="Current phase 2",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
    ),
    OpenWattSensorEntityDescription(
        key="active_current_l3_a",
        json_key="active_current_l3_a",
        name="Current phase 3",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
    ),
    OpenWattSensorEntityDescription(
        key="active_current_a",
        json_key="active_current_a",
        name="Current total",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
    ),
    # Diagnostics
    OpenWattSensorEntityDescription(
        key="active_tariff",
        json_key="active_tariff",
        name="Active tariff",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    OpenWattSensorEntityDescription(
        key="smr_version",
        json_key="smr_version",
        name="SMR version",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
    ),
    OpenWattSensorEntityDescription(
        key="wifi_strength",
        json_key="wifi_strength",
        name="WiFi strength",
        native_unit_of_measurement=PERCENTAGE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    OpenWattSensorEntityDescription(
        key="meter_id",
        json_key="unique_id",
        name="Meter ID",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    OpenWattSensorEntityDescription(
        key="meter_model",
        json_key="meter_model",
        name="Meter model",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    OpenWattSensorEntityDescription(
        key="wifi_ssid",
        json_key="wifi_ssid",
        name="WiFi SSID",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up OpenWatt sensors from a config entry."""
    runtime = hass.data[DOMAIN][entry.entry_id]
    coordinator: OpenWattDataUpdateCoordinator = runtime.coordinator

    entities: list[OpenWattSensor] = []
    for description in SENSOR_DESCRIPTIONS:
        if description.optional and (
            coordinator.data is None
            or description.json_key not in coordinator.data.telemetry
        ):
            continue
        entities.append(
            OpenWattSensor(
                coordinator,
                runtime.device_info,
                runtime.device_id,
                description,
            )
        )

    async_add_entities(entities)


class OpenWattSensor(OpenWattEntity, SensorEntity):
    """Representation of an OpenWatt sensor."""

    entity_description: OpenWattSensorEntityDescription

    def __init__(
        self,
        coordinator: OpenWattDataUpdateCoordinator,
        device_info: Any,
        device_id: str,
        description: OpenWattSensorEntityDescription,
    ) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, device_info, device_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        """Return the current sensor value."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.telemetry.get(self.entity_description.json_key)
