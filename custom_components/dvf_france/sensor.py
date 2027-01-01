"""Sensors of Property Sales France."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import CURRENCY_EURO, UnitOfArea
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN
from .coordinator import DvfConfigEntry, DvfCoordinator

PARALLEL_UPDATES = 0

SENSORS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="median_price_m2",
        translation_key="median_price_m2",
        native_unit_of_measurement=f"{CURRENCY_EURO}/m²",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="transactions_count",
        translation_key="transactions_count",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="latest_sale_price",
        translation_key="latest_sale_price",
        device_class=SensorDeviceClass.MONETARY,
        native_unit_of_measurement=CURRENCY_EURO,
    ),
    SensorEntityDescription(
        key="avg_surface",
        translation_key="avg_surface",
        device_class=SensorDeviceClass.AREA,
        native_unit_of_measurement=UnitOfArea.SQUARE_METERS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: DvfConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(DvfSensor(entry.runtime_data, description) for description in SENSORS)


class DvfSensor(CoordinatorEntity[DvfCoordinator], SensorEntity):
    """One figure of the last answer."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(self, coordinator: DvfCoordinator, description: SensorEntityDescription) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self) -> Any:
        return self.coordinator.data.get(self.entity_description.key)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """The day of the latest sale: the data is published twice a year."""
        if self.entity_description.key != "latest_sale_price":
            return None
        return {"date": self.coordinator.data.get("latest_sale_date")}
