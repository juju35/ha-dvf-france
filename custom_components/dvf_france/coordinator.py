"""DataUpdateCoordinator of Property Sales France."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_RADIUS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import ApiError, fetch_sales
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

type DvfConfigEntry = ConfigEntry[DvfCoordinator]


class DvfCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Reads the sales around a point."""

    config_entry: DvfConfigEntry

    def __init__(self, hass: HomeAssistant, entry: DvfConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(hours=24))

    async def _async_update_data(self) -> dict[str, Any]:
        area = self.config_entry.data
        try:
            return await fetch_sales(
                self.hass,
                async_get_clientsession(self.hass),
                area[CONF_LATITUDE],
                area[CONF_LONGITUDE],
                area[CONF_RADIUS],
            )
        except ApiError as err:
            raise UpdateFailed(str(err)) from err
