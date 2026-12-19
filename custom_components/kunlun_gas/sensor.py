from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import KunlunGasCoordinator


@dataclass(frozen=True, kw_only=True)
class GasSensorDescription(SensorEntityDescription):
    data_key: str


SENSORS = (
    GasSensorDescription(key="meter_type", translation_key="meter_type", data_key="meterTypeDesc"),
    GasSensorDescription(key="remote_meter_balance", translation_key="remote_meter_balance", data_key="remoteMeterBalance"),
    GasSensorDescription(
        key="remote_meter_last_communication",
        translation_key="remote_meter_last_communication",
        data_key="remoteMeterLastCommunicationTime",
    ),
    GasSensorDescription(key="last_reading_time", translation_key="last_reading_time", data_key="readingLastTime"),
    GasSensorDescription(key="amount_due", translation_key="amount_due", data_key="oweAmount"),
    GasSensorDescription(key="account_balance", translation_key="account_balance", data_key="endBalance"),
    GasSensorDescription(key="previous_balance", translation_key="previous_balance", data_key="beginBalance"),
    GasSensorDescription(key="average_price", translation_key="average_price", data_key="averagePrice"),
    GasSensorDescription(key="overdue", translation_key="overdue", data_key="overdue"),
    GasSensorDescription(key="gas_fee", translation_key="gas_fee", data_key="gasFee"),
    GasSensorDescription(key="gas_volume", translation_key="gas_volume", data_key="gasVolume"),
    GasSensorDescription(key="payment_permitted", translation_key="payment_permitted", data_key="payPermitted"),
    GasSensorDescription(key="remote_transmission", translation_key="remote_transmission", data_key="isRemoteTransmit"),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: KunlunGasCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        KunlunGasSensor(coordinator, entry, description)
        for description in SENSORS
    )


class KunlunGasSensor(CoordinatorEntity[KunlunGasCoordinator], SensorEntity):
    entity_description: GasSensorDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: KunlunGasCoordinator,
        entry: ConfigEntry,
        description: GasSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.data_key}"
        region_name = entry.title or "Kunlun Gas"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": region_name,
            "manufacturer": "PetroChina",
            "model": "Kunlun Gas",
        }

    @property
    def native_value(self) -> str | int | float | None:
        value: Any = self.coordinator.data.get(self.entity_description.data_key)
        if value is None or isinstance(value, (dict, list)):
            return None
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (str, int, float)):
            return value
        return str(value)
