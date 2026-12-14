"""One button per built-in mode, plus Slow / Normal / Fast effect speed."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity

from . import protocol
from .entity import XmasEntity

SPEEDS = {"Slow": (10, "mdi:speedometer-slow"), "Normal": (50, "mdi:speedometer-medium"), "Fast": (90, "mdi:speedometer")}


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    light = entry.runtime_data
    async_add_entities(
        [ModeButton(light, name) for name in protocol.EFFECTS]
        + [SpeedButton(light, name, speed, icon) for name, (speed, icon) in SPEEDS.items()]
    )


class ModeButton(XmasEntity, ButtonEntity):
    _attr_icon = "mdi:string-lights"

    def __init__(self, light, mode: str) -> None:
        super().__init__(light)
        self._mode = mode
        self._attr_name = mode
        self._attr_unique_id = f"{light.address}_mode_{protocol.EFFECTS[mode]}"

    async def async_press(self) -> None:
        await self._light.turn_on(effect=self._mode)


class SpeedButton(XmasEntity, ButtonEntity):
    def __init__(self, light, name: str, speed: int, icon: str) -> None:
        super().__init__(light)
        self._speed = speed
        self._attr_name = f"Speed {name}"
        self._attr_icon = icon
        self._attr_unique_id = f"{light.address}_speed_{name.lower()}"

    async def async_press(self) -> None:
        await self._light.set_speed(self._speed)
