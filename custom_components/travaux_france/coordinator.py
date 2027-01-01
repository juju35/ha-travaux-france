"""DataUpdateCoordinator of Roadworks France."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_RADIUS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import ApiError, fetch_roadworks
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

type TravauxConfigEntry = ConfigEntry[TravauxCoordinator]


class TravauxCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Reads the road events around a point."""

    config_entry: TravauxConfigEntry

    def __init__(self, hass: HomeAssistant, entry: TravauxConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(minutes=30))

    async def _async_update_data(self) -> dict[str, Any]:
        area = self.config_entry.data
        try:
            return await fetch_roadworks(
                self.hass,
                async_get_clientsession(self.hass),
                area[CONF_LATITUDE],
                area[CONF_LONGITUDE],
                area[CONF_RADIUS],
            )
        except ApiError as err:
            raise UpdateFailed(str(err)) from err
