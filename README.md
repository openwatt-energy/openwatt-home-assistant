# OpenWatt P1M5 — Home Assistant integration

Home Assistant integration for the [OpenWatt P1M5](https://github.com/openwatt-energy/openwatt-firmware-p1m5)
smart-meter dongle. It reads a Belgian/DSMR electricity meter over the P1 port and
publishes the data over your local network.

This integration polls the dongle's local REST API and exposes energy, power,
voltage and current as proper Home Assistant sensors — with `total_increasing`
energy entities ready for the energy dashboard.

## Features

- **Auto-discovery** via mDNS/zeroconf (`_openwatt._tcp.local.`) — requires firmware `v1.0.48-rc1` or later.
- **Guided UI setup** (config flow) — no YAML.
- **Energy dashboard ready** — import/export per tariff as `total_increasing` sensors.
- Per-phase power, voltage and current.
- Connection state (meter / WiFi / cloud / AP mode) as binary sensors.
- Diagnostics download support.

## Requirements

- A P1M5 dongle running firmware **v1.0.48-rc1 or later** (for auto-discovery).
  Older firmware works too, but must be added manually by IP address.
- Home Assistant **2024.1.0** or newer.

## Installation

### HACS (recommended)

1. Add this repository as a [custom repository](https://hacs.xyz/docs/faq/custom_repositories)
   in HACS (category *Integration*).
2. Search for **OpenWatt P1M5** and install it.
3. Restart Home Assistant.

### Manual

Copy the `custom_components/openwatt_p1m5` directory into your Home Assistant
`custom_components/` directory and restart Home Assistant:

```sh
cp -r custom_components/openwatt_p1m5 /config/custom_components/
```

## Configuration

1. In Home Assistant, go to **Settings → Devices & Services → Add Integration**.
2. Search for **OpenWatt P1M5**.
   - If the dongle is on the same network it is discovered automatically.
   - Otherwise enter its IP address or hostname manually.
3. Optionally adjust the poll interval (default 10 s).

The dongle's web UI is reachable from the device page ("Visit" button) for
on-dongle settings.

## Entities

The integration creates a single device (the dongle) with these entities:

| Type | Entities |
|------|----------|
| Energy (`total_increasing`, kWh) | Total import/export and per-tariff (T1–T2, T3–T5 when the meter reports them) |
| Power (`measurement`, W) | Net power, per-phase, average, monthly peak |
| Voltage (`measurement`, V) | Phase 1–3 |
| Current (`measurement`, A) | Phase 1–3 and total |
| Diagnostic sensors | Active tariff, SMR version, WiFi strength, meter ID/model, WiFi SSID |
| Binary sensors | Meter connected, WiFi connected, cloud connected, AP mode |

## Development

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-test.txt
pytest
ruff check custom_components tests
```

## License

[Apache-2.0](LICENSE)
