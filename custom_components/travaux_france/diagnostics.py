"""Diagnostics: the figures and the radius, never the place."""

from __future__ import annotations

from typing import Any

from homeassistant.const import CONF_RADIUS
from homeassistant.core import HomeAssistant

from .const import VERSION
from .coordinator import TravauxConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: TravauxConfigEntry) -> dict[str, Any]:
    coordinator = entry.runtime_data
    error = coordinator.last_exception
    return {
        "version": VERSION,
        "radius": entry.data[CONF_RADIUS],
        "last_update_success": coordinator.last_update_success,
        "last_error": type(error).__name__ if error else None,
        "data": {k: v for k, v in (coordinator.data or {}).items() if k != "nearest_event"},
    }
