"""Base entity for the RF Fan integration."""

from __future__ import annotations

from homeassistant.helpers.entity import DeviceInfo, Entity

from . import RfFanConfigEntry, async_send_code
from .const import DOMAIN


class RfFanBaseEntity(Entity):
    """Base class shared by the fan and the LED switch.

    All RF devices are write-only, so every entity is optimistic
    (``assumed_state``) and does not poll.
    """

    _attr_has_entity_name = True
    _attr_assumed_state = True
    _attr_should_poll = False

    def __init__(self, entry: RfFanConfigEntry) -> None:
        """Initialize the entity and group it under a single device."""
        self._entry = entry
        self._transmitter_id: str = entry.runtime_data
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="RF Fan",
            model="433.92 MHz RF Fan",
        )

    async def _async_send(self, timings: list[int]) -> None:
        """Transmit a captured frame through the configured transmitter."""
        await async_send_code(self.hass, self._transmitter_id, timings)
