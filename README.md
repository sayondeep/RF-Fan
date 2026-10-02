# RF Fan

A Home Assistant custom integration that controls a **433.92 MHz RF ceiling fan**
through the new [`radio_frequency`](https://www.home-assistant.io/integrations/radio_frequency/)
entity platform (Home Assistant 2026.5+).

It exposes a **Fan** entity (6 speeds) and an **LED** switch, and sends the fan's
captured OOK codes through any compatible `radio_frequency` transmitter — here, an
ESPHome device with a **CC1101** wired to an **ESP32-C3**.

```
HA UI / automations
        │
        ▼
fan.rf_fan + switch.rf_fan_led        (this integration)
        │  OOKCommand(timings, 433.92 MHz, OOK)
        ▼
radio_frequency core entity
        │  ESPHome native API
        ▼
ESPHome ir_rf_proxy  ──►  remote_transmitter  ──►  CC1101 (GDO0)
        │
        ▼
   433.92 MHz OOK  ──►  physical RF fan
```

---

## Requirements

| Component | Needed |
|-----------|--------|
| Home Assistant | 2026.5+ (ships the `radio_frequency` platform) |
| ESPHome | 2026.5.0+ (ships the `ir_rf_proxy` RF platform) |
| Hardware | ESP32-C3 + CC1101 433 MHz module + 17.3 cm antenna |
| Python lib | `rf-protocols` (provided by Home Assistant's `radio_frequency` integration; not pinned here) |

There are two parts to set up: the **ESPHome RF proxy** (firmware) and this
**custom integration** (Home Assistant).

---

## Part 1 — ESPHome RF proxy

The firmware lives in [`esphome/cc1101-proxy.yaml`](esphome/cc1101-proxy.yaml). It is a
transmit-only proxy: it does nothing on its own except expose the CC1101 to Home
Assistant as a `radio_frequency` transmitter.

### Wiring (ESP32-C3 ↔ CC1101)

> The CC1101 is **3.3 V only** — 5 V will destroy it.
> On ESP32-C3, **GPIO6–GPIO11 are reserved for flash** and must not be used.

| CC1101 pin | ESP32-C3 pin | Function |
|-----------|-------------|----------|
| VCC | 3V3 | Power (3.3 V only) |
| GND | GND | Ground |
| MOSI | GPIO5 | SPI data out |
| MISO | GPIO3 | SPI data in |
| SCK | GPIO4 | SPI clock |
| CSN | GPIO0 | SPI chip select |
| GDO0 | GPIO1 | TX data |
| GDO2 | — | Not needed for a transmit-only proxy |

### Flash

1. Provide WiFi credentials via a local `secrets.yaml` (referenced as `wifi_ssid` /
   `wifi_password`).
2. Flash:

```bash
esphome run esphome/cc1101-proxy.yaml
```

After it boots and connects, the ESPHome device gains a `CC1101 RF Transmitter`
entity in Home Assistant (used indirectly by this integration, not directly).

---

## Part 2 — Install the custom integration

Home Assistant runs in Docker, so the integration is mounted into the config's
`custom_components` directory. Add this volume to the `homeassistant` service in
`compose.yml`:

```yaml
    volumes:
      - /Users/sayon/apps/homeassistant/config:/config
      - /home/sayon/apps/RF-Fan:/config/custom_components/rf_fan
      - /etc/localtime:/etc/localtime:ro
      - /run/dbus:/run/dbus:ro
```

Then recreate the container:

```bash
docker compose up -d
```

> The `esphome/` subfolder and this `README.md` are ignored by Home Assistant;
> only `manifest.json`, the `*.py` modules, and `translations/` are loaded.

### Configure

1. Settings → Devices & Services → **Add Integration** → **RF Fan**.
2. Pick the `CC1101 RF Transmitter` from the dropdown.

If the dropdown says *no compatible transmitter*, the ESPHome `radio_frequency`
entity hasn't loaded — re-check Part 1 (ESPHome version and flash).

---

## Entities

| Entity | Type | Behavior |
|--------|------|----------|
| `fan.rf_fan` | Fan | On/off + 6 discrete speeds |
| `switch.rf_fan_led` | Switch | Toggles the fan's LED |

Both are **optimistic** (`assumed_state`): the fan's Power and LED buttons are
single toggle codes, so Home Assistant assumes the resulting state. Using the
physical remote will not update Home Assistant.

---

## How it works

The captured raw OOK frames live in [`const.py`](const.py) (`POWER`, `LED`,
`SPEED_1`…`SPEED_6`). Each command is wrapped in an `rf_protocols.OOKCommand` and
sent via `radio_frequency.async_send_command`.

The physical remote re-sends each frame ~5 times per press, and the fan ignores a
single frame. `REPEAT_COUNT = 4` in `const.py` means the command is sent
`repeat_count + 1 = 5` times (ESPHome semantics), replicating the remote.

### Tuning reliability

If a button is unreliable, raise `REPEAT_COUNT` in `const.py` (the `rpi_rf`
equivalent uses ~10 repeats). Re-saving the file and reloading the integration is
enough — no re-flash needed.

---

## Limitations

- Optimistic state only (no feedback from the fan).
- Power and LED are toggle codes; speeds are absolute.
- Fixed-code device only — rolling-code remotes are not supported.

---

## Files

| Path | Purpose |
|------|---------|
| `manifest.json` | Integration metadata, dependencies, `rf-protocols` requirement |
| `const.py` | Domain, frequency, repeat count, captured code arrays |
| `__init__.py` | Config-entry setup + `async_send_code` helper |
| `config_flow.py` | Transmitter selection (filtered by 433.92 MHz / OOK) |
| `entity.py` | Shared base entity (device grouping, send helper) |
| `fan.py` | Fan entity (6 speeds, optimistic Power toggle) |
| `switch.py` | LED switch (optimistic) |
| `strings.json`, `translations/en.json` | UI strings |
| `esphome/cc1101-proxy.yaml` | ESPHome firmware for the CC1101 RF proxy |

---

## License

MIT
