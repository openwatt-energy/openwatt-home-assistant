"""Tests for the OpenWatt P1M5 sensor platform."""

from __future__ import annotations

from unittest.mock import Mock

from custom_components.openwatt_p1m5.coordinator import OpenWattData
from custom_components.openwatt_p1m5.sensor import SENSOR_DESCRIPTIONS, OpenWattSensor


def _make_sensor(key: str, telemetry: dict) -> OpenWattSensor:
    coordinator = Mock()
    coordinator.data = OpenWattData(telemetry=telemetry, state={})
    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == key)
    return OpenWattSensor(coordinator, Mock(), "P1A1B2C3", description)


def test_native_value_is_read_from_telemetry() -> None:
    """Test the sensor value is read from the telemetry dict."""
    sensor = _make_sensor("active_power_w", {"active_power_w": 1234.5})
    assert sensor.native_value == 1234.5


def test_unique_id_is_scoped_to_device() -> None:
    """Test the unique id is prefixed with the device id."""
    sensor = _make_sensor("active_power_w", {"active_power_w": 0})
    assert sensor.unique_id == "P1A1B2C3_active_power_w"


def test_missing_key_returns_none() -> None:
    """Test a missing key yields an unavailable sensor."""
    sensor = _make_sensor("active_power_w", {})
    assert sensor.native_value is None


def test_energy_sensors_are_total_increasing() -> None:
    """Test energy sensors use the total_increasing state class."""
    desc = next(d for d in SENSOR_DESCRIPTIONS if d.key == "total_power_import_kwh")
    assert desc.state_class == "total_increasing"
    assert desc.device_class == "energy"


def test_optional_tariffs_are_marked() -> None:
    """Test optional tariff sensors are flagged as optional."""
    desc = next(d for d in SENSOR_DESCRIPTIONS if d.key == "total_power_import_t3_kwh")
    assert desc.optional is True
