"""Config flow of Roadworks France."""

from __future__ import annotations

from itertools import chain, count
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME, CONF_RADIUS
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import LocationSelector, LocationSelectorConfig

from .client import ApiError, fetch_roadworks
from .const import DEFAULT_RADIUS_M, DOMAIN, MAX_RADIUS_M


class TravauxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Asks for the area to watch, the home of Home Assistant by default."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        home = self.hass.config
        area = {CONF_LATITUDE: home.latitude, CONF_LONGITUDE: home.longitude, CONF_RADIUS: DEFAULT_RADIUS_M}
        # Every area has a name of its own, or their sensors could not be told apart.
        taken = {entry.title for entry in self._async_current_entries()}
        name = next(n for n in chain(["Roadworks"], (f"Roadworks {i}" for i in count(2))) if n not in taken)
        if user_input is not None:
            name = user_input[CONF_NAME].strip() or name
            area = {CONF_RADIUS: DEFAULT_RADIUS_M, **user_input[CONF_LOCATION]}
            lat, lon, radius = area[CONF_LATITUDE], area[CONF_LONGITUDE], round(area[CONF_RADIUS])
            await self.async_set_unique_id(f"{lat:.4f}_{lon:.4f}")
            self._abort_if_unique_id_configured()
            if radius > MAX_RADIUS_M:
                errors["base"] = "radius_too_large"
            else:
                try:
                    await fetch_roadworks(self.hass, async_get_clientsession(self.hass), lat, lon, radius)
                except ApiError:
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=name, data={CONF_LATITUDE: lat, CONF_LONGITUDE: lon, CONF_RADIUS: radius}
                    )
        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=name): str,
                vol.Required(CONF_LOCATION, default=area): LocationSelector(
                    LocationSelectorConfig(radius=True, icon="mdi:road-variant")
                ),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=schema, errors=errors, description_placeholders={"max": "100 km"}
        )
