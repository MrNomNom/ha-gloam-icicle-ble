"""Dual-colour Christmas lights over BLE (IOTBT product 0x49)."""
from __future__ import annotations

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .device import XmasLight

DOMAIN = "xmas_dual_ble"
PLATFORMS = [Platform.LIGHT, Platform.NUMBER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    light = XmasLight(hass, entry.unique_id, entry.title)
    entry.runtime_data = light
    if info := bluetooth.async_last_service_info(hass, light.address, connectable=False):
        light.handle_advert(info)
    entry.async_on_unload(
        bluetooth.async_register_callback(
            hass,
            light.handle_advert,
            bluetooth.BluetoothCallbackMatcher(address=light.address),
            bluetooth.BluetoothScanningMode.PASSIVE,
        )
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.disconnect()
    return unloaded
