"""Sensor platform for Property Sales France."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import AREA_SQUARE_METERS, CURRENCY_EURO
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DvfCoordinator


@dataclass(frozen=True, kw_only=True)
class DvfSensorDescription(SensorEntityDescription):
    """Describes a DVF sensor."""


SENSORS: tuple[DvfSensorDescription, ...] = (
    DvfSensorDescription(
        key="median_price_m2",
        translation_key="median_price_m2",
        native_unit_of_measurement=f"{CURRENCY_EURO}/m²",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    DvfSensorDescription(
        key="transactions_count",
        translation_key="transactions_count",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    DvfSensorDescription(
        key="latest_sale_price",
        translation_key="latest_sale_price",
        device_class=SensorDeviceClass.MONETARY,
        native_unit_of_measurement=CURRENCY_EURO,
    ),
    DvfSensorDescription(
        key="avg_surface",
        translation_key="avg_surface",
        native_unit_of_measurement=AREA_SQUARE_METERS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: DvfCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(DvfSensor(coordinator, entry.entry_id, desc) for desc in SENSORS)


class DvfSensor(CoordinatorEntity[DvfCoordinator], SensorEntity):
    """DVF property market sensor."""

    _attr_has_entity_name = True
    entity_description: DvfSensorDescription

    def __init__(self, coordinator: DvfCoordinator, entry_id: str, description: DvfSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"

    @property
    def native_value(self) -> Any:
        return (self.coordinator.data or {}).get(self.entity_description.key)
