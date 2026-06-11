"""Fan platform for the RF Fan integration."""

from __future__ import annotations

import math
from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util.percentage import (
    percentage_to_ranged_value,
    ranged_value_to_percentage,
)
from homeassistant.util.scaling import int_states_in_range

from . import RfFanConfigEntry
from .const import POWER, SPEEDS
from .entity import RfFanBaseEntity

# Discrete speeds 1..6 (off is not part of the range).
SPEED_RANGE = (1, len(SPEEDS))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RfFanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the RF fan from a config entry."""
    async_add_entities([RfFan(entry)])


class RfFan(RfFanBaseEntity, FanEntity):
    """A 433.92 MHz RF ceiling fan with 6 discrete speeds.

    State is optimistic. ``Power`` is a single toggle code (same frame turns the
    fan on and off), while each speed has its own absolute code.
    """

    _attr_name = None  # primary entity -> takes the device name
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    def __init__(self, entry: RfFanConfigEntry) -> None:
        """Initialize the fan."""
        super().__init__(entry)
        self._attr_unique_id = f"{entry.entry_id}_fan"
        self._is_on = False
        self._percentage = 0

    @property
    def is_on(self) -> bool:
        """Return whether the fan is on (optimistic)."""
        return self._is_on

    @property
    def percentage(self) -> int:
        """Return the current speed as a percentage."""
        return self._percentage

    @property
    def speed_count(self) -> int:
        """Return the number of supported speeds."""
        return int_states_in_range(SPEED_RANGE)

    async def async_set_percentage(self, percentage: int) -> None:
        """Set the fan speed by selecting the matching speed code."""
        if percentage == 0:
            await self.async_turn_off()
            return

        speed = math.ceil(percentage_to_ranged_value(SPEED_RANGE, percentage))
        speed = max(1, min(speed, len(SPEEDS)))
        await self._async_send(SPEEDS[speed - 1])

        self._percentage = ranged_value_to_percentage(SPEED_RANGE, speed)
        self._is_on = True
        self.async_write_ha_state()

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Turn the fan on, optionally at a given speed."""
        if percentage is not None:
            await self.async_set_percentage(percentage)
            return

        if not self._is_on:
            await self._async_send(POWER)

        self._is_on = True
        if self._percentage == 0:
            self._percentage = ranged_value_to_percentage(SPEED_RANGE, 1)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the fan off via the Power toggle code."""
        if self._is_on:
            await self._async_send(POWER)

        self._is_on = False
        self._percentage = 0
        self.async_write_ha_state()
