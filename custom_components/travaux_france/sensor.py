"""Sensor platform for Roadworks France."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import TravauxCoordinator


@dataclass(frozen=True, kw_only=True)
class TravauxSensorDescription(SensorEntityDescription):
    """Describes a Roadworks France sensor."""


SENSORS: tuple[TravauxSensorDescription, ...] = (
    TravauxSensorDescription(
        key="roadworks_count",
        translation_key="roadworks_count",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    TravauxSensorDescription(
        key="closures_count",
        translation_key="closures_count",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    TravauxSensorDescription(
        key="nearest_km",
        translation_key="nearest_km",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    TravauxSensorDescription(key="latest_event", translation_key="latest_event"),
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: TravauxCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(TravauxSensor(coordinator, entry.entry_id, desc) for desc in SENSORS)


class TravauxSensor(CoordinatorEntity[TravauxCoordinator], SensorEntity):
    """Roadworks sensor."""

    _attr_has_entity_name = True
    entity_description: TravauxSensorDescription

    def __init__(self, coordinator: TravauxCoordinator, entry_id: str, description: TravauxSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"

    @property
    def native_value(self) -> Any:
        return (self.coordinator.data or {}).get(self.entity_description.key)
