"""Light entity: on/off, brightness, and the built-in modes as effects."""
from __future__ import annotations

from homeassistant.components.light import ATTR_BRIGHTNESS, ATTR_EFFECT, ColorMode, LightEntity, LightEntityFeature

from . import protocol
from .entity import XmasEntity


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([XmasLightEntity(entry.runtime_data)])


class XmasLightEntity(XmasEntity, LightEntity):
    _attr_name = None
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = list(protocol.EFFECTS)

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
    def effect(self) -> str | None:
        return self._light.effect

    async def async_turn_on(self, **kwargs) -> None:
        brightness = kwargs.get(ATTR_BRIGHTNESS)
        await self._light.turn_on(
            brightness=None if brightness is None else max(1, round(brightness * 100 / 255)),
            effect=kwargs.get(ATTR_EFFECT),
        )

    async def async_turn_off(self, **kwargs) -> None:
        await self._light.turn_off()
