from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .clientlib import KunlunGasClient, KunlunGasError
from .const import CONF_USER_CODE, DEFAULT_SCAN_INTERVAL_HOURS, DOMAIN, REGIONS


class KunlunGasCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(self, hass: HomeAssistant, entry) -> None:
        super().__init__(
            hass,
            logger=logging.getLogger(__name__),
            name=DOMAIN,
            update_interval=timedelta(hours=DEFAULT_SCAN_INTERVAL_HOURS),
        )
        self._hass = hass
        self._entry = entry
        self._client = KunlunGasClient(session=async_get_clientsession(hass))

    async def _async_update_data(self) -> dict[str, Any]:
        region = REGIONS[self._entry.data["region"]]
        try:
            return await self._client.fetch_balance(
                self._entry.data[CONF_USER_CODE], region.key
            )
        except KunlunGasError as err:
            raise UpdateFailed(str(err)) from err
