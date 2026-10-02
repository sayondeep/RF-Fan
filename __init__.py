"""The RF Fan integration.

Drives a 433.92 MHz RF ceiling fan by replaying captured OOK frames through a
Home Assistant ``radio_frequency`` transmitter entity (for example, an ESPHome
device exposing a CC1101 via the ``ir_rf_proxy`` platform).
"""

from __future__ import annotations

from rf_protocols.commands.ook import OOKCommand

from homeassistant.components.radio_frequency import async_send_command
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_TRANSMITTER, FREQUENCY, REPEAT_COUNT

# The config entry stores the selected transmitter entity id in runtime_data.
type RfFanConfigEntry = ConfigEntry[str]

PLATFORMS: list[Platform] = [Platform.FAN, Platform.SWITCH]


async def async_setup_entry(hass: HomeAssistant, entry: RfFanConfigEntry) -> bool:
    """Set up RF Fan from a config entry."""
    entry.runtime_data = entry.data[CONF_TRANSMITTER]
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: RfFanConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_send_code(
    hass: HomeAssistant, transmitter_id: str, timings: list[int]
) -> None:
    """Send a captured OOK frame through the selected RF transmitter."""
    command = OOKCommand(
        frequency=FREQUENCY,
        timings=timings,
        repeat_count=REPEAT_COUNT,
    )
    await async_send_command(hass, transmitter_id, command)
