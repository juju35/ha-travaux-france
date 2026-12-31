"""DataUpdateCoordinator for Roadworks France."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import fetch_roadworks
from .const import CONF_LAT, CONF_LON, CONF_RADIUS_KM, DEFAULT_RADIUS_KM, DOMAIN, UPDATE_INTERVAL_MINUTES

_LOGGER = logging.getLogger(__name__)


class TravauxCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls French roadworks around home coordinates."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=timedelta(minutes=UPDATE_INTERVAL_MINUTES))
        self.lat = float(config[CONF_LAT])
        self.lon = float(config[CONF_LON])
        self.radius_km = float(config.get(CONF_RADIUS_KM, DEFAULT_RADIUS_KM))

    async def _async_update_data(self) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        try:
            return await fetch_roadworks(session, self.lat, self.lon, self.radius_km)
        except Exception as err:
            raise UpdateFailed(f"Error fetching roadworks: {err}") from err
