"""DataUpdateCoordinator for Property Sales France."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import fetch_dvf_summary
from .const import CONF_COMMUNE, CONF_RADIUS_M, DEFAULT_RADIUS_M, DOMAIN, UPDATE_INTERVAL_HOURS

_LOGGER = logging.getLogger(__name__)


class DvfCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls DVF open data for a configured commune."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(hours=UPDATE_INTERVAL_HOURS),
        )
        self.commune_code = str(config[CONF_COMMUNE])
        self.radius_m = int(config.get(CONF_RADIUS_M, DEFAULT_RADIUS_M))

    async def _async_update_data(self) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        try:
            return await fetch_dvf_summary(session, self.commune_code, self.radius_m)
        except Exception as err:
            raise UpdateFailed(f"Error fetching DVF data: {err}") from err
