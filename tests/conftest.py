"""Fixtures for OpenWatt P1M5 tests."""

import sys
from pathlib import Path

pytest_plugins = "pytest_homeassistant_custom_component"

sys.path.insert(0, str(Path(__file__).parent.parent / "custom_components"))
