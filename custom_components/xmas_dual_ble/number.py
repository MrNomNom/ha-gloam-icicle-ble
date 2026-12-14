"""Effect speed (0-100, 100 fastest)."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity

from .entity import XmasEntity


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([XmasSpeed(entry.runtime_data)])


class XmasSpeed(XmasEntity, NumberEntity):
    _attr_translation_key = "effect_speed"
    _attr_icon = "mdi:speedometer"
    _attr_native_min_value, _attr_native_max_value, _attr_native_step = 0, 100, 1

    def __init__(self, light) -> None:
        super().__init__(light)
        self._attr_unique_id = f"{light.address}_speed"

    @property
    def native_value(self) -> int:
        return self._light.speed

    async def async_set_native_value(self, value: float) -> None:
        await self._light.set_speed(int(value))
