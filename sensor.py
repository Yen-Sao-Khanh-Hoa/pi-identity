
"""Sensor platform for Pi Identity."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, DATA_PI_SERIAL


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Pi Identity sensor."""

    data = hass.data[DOMAIN][entry.entry_id]
    serial = data[DATA_PI_SERIAL]

    async_add_entities([
        PiSerialSensor(serial)
    ])


class PiSerialSensor(SensorEntity):
    """Sensor containing the Raspberry Pi serial."""

    _attr_name = "Pi Serial"
    _attr_has_entity_name = False
    _attr_entity_registry_enabled_default = True

    def __init__(self, serial: str | None) -> None:
        """Initialize the sensor."""

        self._attr_unique_id = "pi_serial"
        self._attr_native_value = serial

        if serial:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, serial)},
                name="Raspberry Pi",
                manufacturer="Raspberry Pi",
            )
