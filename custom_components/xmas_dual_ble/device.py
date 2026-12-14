"""One light: BLE connection, commands, and state read from its advertisements."""
from __future__ import annotations

import asyncio
from collections.abc import Callable
import logging

from bleak.exc import BleakError
from bleak_retry_connector import BleakClientWithServiceCache, establish_connection

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later

from . import protocol

_LOGGER = logging.getLogger(__name__)
DISCONNECT_DELAY = 30  # s; the light takes one connection at a time, so free it for the vendor app


class XmasLight:
    """State and commands for one light string."""

    def __init__(self, hass: HomeAssistant, address: str, name: str) -> None:
        self.hass, self.address, self.name = hass, address, name
        self.is_on: bool | None = None
        self.effect: str | None = None
        self.speed = 50  # 0-100
        self.brightness = 100  # 0-100; not reported by the light, so the last value sent
        self.mix = 50  # 0 = C1 .. 100 = C2; not reported either
        self._client: BleakClientWithServiceCache | None = None
        self._lock = asyncio.Lock()
        self._seq = 0
        self._cancel_disconnect: Callable[[], None] | None = None
        self._listeners: list[Callable[[], None]] = []

    def add_listener(self, update: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(update)
        return lambda: self._listeners.remove(update)

    def _notify(self) -> None:
        for update in self._listeners:
            update()

    @callback
    def handle_advert(self, info: bluetooth.BluetoothServiceInfoBleak, _change=None) -> None:
        state = protocol.parse_state(info.manufacturer_data.get(protocol.MANUFACTURER_ID, b""))
        if state is None:
            return
        self.is_on = state["on"]
        if "effect" in state:
            self.effect = state["effect"]
        self.speed = state.get("speed", self.speed)
        self._notify()

    async def turn_on(self, brightness: int | None = None, mix: int | None = None, effect: str | None = None) -> None:
        if brightness is not None:
            self.brightness = brightness
        if mix is not None:
            self.mix, self.effect = mix, None
        if effect is not None:
            self.effect = effect
        if not self.is_on:
            await self._send(protocol.power(True), 0x0A)
        if self.effect in protocol.EFFECTS:
            await self._send(protocol.effect(protocol.EFFECTS[self.effect], self.speed, self.brightness))
        else:
            await self._send(protocol.static(self.mix, self.brightness))
        self.is_on = True
        self._notify()

    async def turn_off(self) -> None:
        await self._send(protocol.power(False), 0x0A)
        self.is_on = False
        self._notify()

    async def set_speed(self, speed: int) -> None:
        self.speed = speed
        if self.is_on and self.effect in protocol.EFFECTS:
            await self._send(protocol.effect(protocol.EFFECTS[self.effect], speed, self.brightness))
        self._notify()

    async def _send(self, payload: bytes, cmd_id: int = 0x0B) -> None:
        async with self._lock:
            for attempt in (1, 2):  # the light drops the link after power off; reconnect once
                try:
                    if self._client is None or not self._client.is_connected:
                        device = bluetooth.async_ble_device_from_address(self.hass, self.address, connectable=True)
                        if device is None:
                            raise HomeAssistantError(f"{self.name} is not in Bluetooth range")
                        self._client = await establish_connection(
                            BleakClientWithServiceCache, device, self.name, max_attempts=3
                        )
                    self._seq = (self._seq + 1) & 0xFF
                    await self._client.write_gatt_char(
                        protocol.WRITE_UUID, protocol.frame(payload, self._seq, cmd_id), response=False
                    )
                    break
                except BleakError as err:
                    self._client = None
                    if attempt == 2:
                        raise HomeAssistantError(f"{self.name}: {err}") from err
            if self._cancel_disconnect:
                self._cancel_disconnect()
            self._cancel_disconnect = async_call_later(self.hass, DISCONNECT_DELAY, self._delayed_disconnect)

    async def _delayed_disconnect(self, _now) -> None:
        self._cancel_disconnect = None
        await self.disconnect()

    async def disconnect(self) -> None:
        if self._cancel_disconnect:
            self._cancel_disconnect()
            self._cancel_disconnect = None
        async with self._lock:
            if self._client is not None:
                client, self._client = self._client, None
                await client.disconnect()
