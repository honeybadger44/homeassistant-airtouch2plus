"""AirTouch 2+ temperature-report control."""

from __future__ import annotations

from airtouch2.at2plus import At2PlusClient
from airtouch2.protocol.at2plus.crc16_modbus import crc16

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

TOUCHPAD_ADDRESS = 0x90
MAIN_MODULE_ADDRESS = 0x80
TEMPERATURE_REPORT_COMMAND = 0x26


class TouchpadTemperatureMessage:
    """A native Touchpad 1 temperature report understood by AirTouch."""

    def __init__(self, temperature: float, packet_id: int) -> None:
        """Store the reported temperature and packet identifier."""
        self._temperature = temperature
        self._packet_id = packet_id

    def to_bytes(self) -> bytes:
        """Encode the complete AirTouch protocol frame."""
        temperature_tenths = round(self._temperature * 10)
        payload = bytes([0]) + temperature_tenths.to_bytes(
            2, "little", signed=True
        )
        header = bytes(
            [
                MAIN_MODULE_ADDRESS,
                TOUCHPAD_ADDRESS,
                self._packet_id,
                TEMPERATURE_REPORT_COMMAND,
            ]
        ) + len(payload).to_bytes(2, "big")
        return bytes.fromhex("55 55") + header + payload + crc16(header + payload)


class TouchpadTemperatureNumber(NumberEntity):
    """Send a temperature to AirTouch as Touchpad 1 telemetry."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_has_entity_name = True
    _attr_mode = NumberMode.BOX
    _attr_name = "Reported temperature"
    _attr_native_max_value = 40.0
    _attr_native_min_value = 0.0
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_should_poll = False
    _attr_unique_id = "at2plus_touchpad_1_reported_temperature"

    def __init__(self, client: At2PlusClient) -> None:
        """Initialize the temperature-report control."""
        self._client = client
        self._packet_id = 1
        self._attr_native_value = None

    @property
    def device_info(self) -> DeviceInfo:
        """Describe the emulated Touchpad 1 device."""
        return DeviceInfo(
            identifiers={(DOMAIN, "at2plus_touchpad_1")},
            name="AirTouch 2+ Touchpad 1",
            manufacturer="Polyaire",
            model="Emulated temperature source",
        )

    async def async_set_native_value(self, value: float) -> None:
        """Send one temperature report; repetition is controlled by HA."""
        temperature = round(value, 1)
        await self._client.send(
            TouchpadTemperatureMessage(temperature, self._packet_id)
        )
        self._packet_id = self._packet_id % 255 + 1
        self._attr_native_value = temperature
        self.async_write_ha_state()


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Touchpad 1 reported-temperature control."""
    client: At2PlusClient = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities([TouchpadTemperatureNumber(client)])
