"""Config flow for Roadworks France."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_LAT, CONF_LON, CONF_RADIUS_KM, DEFAULT_RADIUS_KM, DOMAIN


class TravauxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle config flow for Roadworks France."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            lat = float(user_input[CONF_LAT])
            lon = float(user_input[CONF_LON])
            await self.async_set_unique_id(f"{DOMAIN}_{lat:.4f}_{lon:.4f}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"Roadworks ({lat:.2f}, {lon:.2f})",
                data={CONF_LAT: lat, CONF_LON: lon, CONF_RADIUS_KM: int(user_input[CONF_RADIUS_KM])},
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_LAT, default=48.1173): vol.Coerce(float),
                vol.Required(CONF_LON, default=-1.6778): vol.Coerce(float),
                vol.Optional(CONF_RADIUS_KM, default=DEFAULT_RADIUS_KM): vol.All(int, vol.Range(min=1, max=100)),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)
