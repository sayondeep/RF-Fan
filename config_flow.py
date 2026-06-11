"""Config flow for the RF Fan integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from rf_protocols import ModulationType

from homeassistant.components.radio_frequency import async_get_transmitters
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector

from .const import CONF_TRANSMITTER, DOMAIN, FREQUENCY


class RfFanConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for RF Fan."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Let the user pick a compatible radio frequency transmitter."""
        try:
            transmitters = async_get_transmitters(
                self.hass, FREQUENCY, ModulationType.OOK
            )
        except HomeAssistantError:
            transmitters = []

        if not transmitters:
            return self.async_abort(reason="no_compatible_transmitters")

        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_TRANSMITTER])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="RF Fan", data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_TRANSMITTER): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=entity_id, label=entity_id)
                            for entity_id in transmitters
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        custom_value=False,
                    )
                )
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)
