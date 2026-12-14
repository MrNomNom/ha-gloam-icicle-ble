"""Set up a light from Bluetooth discovery or by picking it from a list."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.components.bluetooth import BluetoothServiceInfoBleak, async_discovered_service_info
from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_ADDRESS

from .protocol import MANUFACTURER_ID


def _is_light(info: BluetoothServiceInfoBleak) -> bool:
    # shortcut: matches every IOTBT device, not only product 0x49; filter on product if other IOTBT models turn up
    return (info.name or "").startswith("IOTBT") and MANUFACTURER_ID in info.manufacturer_data


class XmasConfigFlow(ConfigFlow, domain="xmas_dual_ble"):
    VERSION = 1

    def __init__(self) -> None:
        self._name = ""
        self._found: dict[str, str] = {}

    async def async_step_bluetooth(self, info: BluetoothServiceInfoBleak):
        await self.async_set_unique_id(info.address)
        self._abort_if_unique_id_configured()
        self._name = info.name
        self.context["title_placeholders"] = {"name": info.name}
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title=self._name, data={})
        self._set_confirm_only()
        return self.async_show_form(step_id="bluetooth_confirm", description_placeholders={"name": self._name})

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=self._found[address], data={})
        configured = self._async_current_ids()
        self._found = {
            i.address: i.name
            for i in async_discovered_service_info(self.hass)
            if _is_light(i) and i.address not in configured
        }
        if not self._found:
            return self.async_abort(reason="no_devices_found")
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_ADDRESS): vol.In({a: f"{n} ({a})" for a, n in self._found.items()})}
            ),
        )
