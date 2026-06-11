"""Switch platform (fan LED) for the RF Fan integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import RfFanConfigEntry
from .const import LED
from .entity import RfFanBaseEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RfFanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the RF fan LED switch from a config entry."""
    async_add_entities([RfFanLed(entry)])


class RfFanLed(RfFanBaseEntity, SwitchEntity):
    """The fan's LED light, toggled by a single RF code.

    Like Power, the LED uses one toggle frame for both on and off, so the
    state is tracked optimistically.
    """

    _attr_translation_key = "led"
    _attr_icon = "mdi:led-on"

    def __init__(self, entry: RfFanConfigEntry) -> None:
        """Initialize the LED switch."""
        super().__init__(entry)
        self._attr_unique_id = f"{entry.entry_id}_led"
        self._attr_is_on = False

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Send the LED toggle code and assume it turned on."""
        await self._async_send(LED)
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Send the LED toggle code and assume it turned off."""
        await self._async_send(LED)
        self._attr_is_on = False
        self.async_write_ha_state()
