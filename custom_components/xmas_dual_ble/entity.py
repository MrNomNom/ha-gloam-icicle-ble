"""Shared device info."""
from __future__ import annotations

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.entity import Entity

from .device import XmasLight


class XmasEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, light: XmasLight) -> None:
        self._light = light
        self._attr_device_info = dr.DeviceInfo(
            identifiers={("xmas_dual_ble", light.address)},
            connections={(dr.CONNECTION_BLUETOOTH, light.address)},
            name=light.name,
            manufacturer="LEDnetWF",
            model="IOTBT dual-colour string (0x49)",
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._light.add_listener(self.async_write_ha_state))
