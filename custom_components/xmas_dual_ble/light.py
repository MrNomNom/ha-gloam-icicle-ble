"""Light entity: brightness, C1/C2 mix as colour temperature, built-in modes as effects."""
from __future__ import annotations

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)

from . import protocol
from .entity import XmasEntity

C1_KELVIN, C2_KELVIN = 2700, 6500  # C1 bulbs look warm, C2 bulbs cool


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([XmasLightEntity(entry.runtime_data)])


class XmasLightEntity(XmasEntity, LightEntity):
    _attr_name = None
    _attr_supported_color_modes = {ColorMode.COLOR_TEMP}
    _attr_color_mode = ColorMode.COLOR_TEMP
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = list(protocol.EFFECTS)
    _attr_min_color_temp_kelvin = C1_KELVIN
    _attr_max_color_temp_kelvin = C2_KELVIN

    def __init__(self, light) -> None:
        super().__init__(light)
        self._attr_unique_id = light.address

    @property
    def is_on(self) -> bool | None:
        return self._light.is_on

    @property
    def brightness(self) -> int:
        return round(self._light.brightness * 255 / 100)

    @property
    def color_temp_kelvin(self) -> int:
        return round(C1_KELVIN + self._light.mix * (C2_KELVIN - C1_KELVIN) / 100)

    @property
    def effect(self) -> str | None:
        return self._light.effect

    async def async_turn_on(self, **kwargs) -> None:
        brightness = kwargs.get(ATTR_BRIGHTNESS)
        kelvin = kwargs.get(ATTR_COLOR_TEMP_KELVIN)
        await self._light.turn_on(
            brightness=None if brightness is None else max(1, round(brightness * 100 / 255)),
            mix=None if kelvin is None else round((kelvin - C1_KELVIN) * 100 / (C2_KELVIN - C1_KELVIN)),
            effect=kwargs.get(ATTR_EFFECT),
        )

    async def async_turn_off(self, **kwargs) -> None:
        await self._light.turn_off()
