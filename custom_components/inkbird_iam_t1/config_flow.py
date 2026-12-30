"""Einrichtung über die Oberfläche."""

from typing import Any

import probatio

from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ADDRESS, CONF_NAME

from .const import DOMAIN
from .parser import parse

DEFAULT_NAME = "Wohnen"


class IamT1ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Gerät auswählen und benennen."""

    VERSION = 1

    def __init__(self) -> None:
        """Flow anlegen."""
        self._address: str | None = None

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Automatisch gefundenes Gerät."""
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        if parse(discovery_info.address, discovery_info.manufacturer_data) is None:
            return self.async_abort(reason="not_supported")
        self._address = discovery_info.address
        self.context["title_placeholders"] = {"name": f"IAM-T1 {self._address[-5:]}"}
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Namen vergeben und bestätigen."""
        assert self._address is not None
        if user_input is not None:
            return self.async_create_entry(title=user_input[CONF_NAME], data={})
        return self.async_show_form(
            step_id="bluetooth_confirm",
            data_schema=probatio.Schema(
                {probatio.Required(CONF_NAME, default=DEFAULT_NAME): str}
            ),
            description_placeholders={"address": self._address},
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manuell hinzugefügt: aus empfangenen Geräten wählen."""
        if user_input is not None:
            await self.async_set_unique_id(
                user_input[CONF_ADDRESS], raise_on_progress=False
            )
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=user_input[CONF_NAME], data={})

        configured = self._async_current_ids(include_ignore=False)
        devices = {
            info.address: f"IAM-T1 ({info.address})"
            for info in async_discovered_service_info(self.hass, False)
            if info.address not in configured
            and parse(info.address, info.manufacturer_data) is not None
        }
        if not devices:
            return self.async_abort(reason="no_devices_found")
        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {
                    probatio.Required(CONF_ADDRESS, default=next(iter(devices))): probatio.In(
                        devices
                    ),
                    probatio.Required(CONF_NAME, default=DEFAULT_NAME): str,
                }
            ),
        )
