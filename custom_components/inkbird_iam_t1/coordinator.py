"""Koordinator: hört nur Advertisements mit, baut keine Verbindung auf."""

import logging

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import (
    BluetoothCallbackMatcher,
    BluetoothChange,
    BluetoothScanningMode,
    BluetoothServiceInfoBleak,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CHECK_INTERVAL, DOMAIN, STALE_AFTER
from .parser import IamT1Reading, parse

_LOGGER = logging.getLogger(__name__)

type IamT1ConfigEntry = ConfigEntry[IamT1Coordinator]


class IamT1Coordinator(DataUpdateCoordinator[IamT1Reading]):
    """Messwerte eines IAM-T1."""

    config_entry: IamT1ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: IamT1ConfigEntry) -> None:
        """Koordinator anlegen."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=CHECK_INTERVAL,
            always_update=False,
        )
        assert entry.unique_id is not None
        self.address: str = entry.unique_id
        self._last_valid: float | None = None
        self._reading: IamT1Reading | None = None

    @callback
    def async_start(self) -> None:
        """Auf Advertisements hören, bis der Eintrag entladen wird."""
        self.config_entry.async_on_unload(
            bluetooth.async_register_callback(
                self.hass,
                self._async_on_advertisement,
                BluetoothCallbackMatcher(address=self.address, connectable=False),
                BluetoothScanningMode.PASSIVE,
            )
        )

    @callback
    def _async_process(self, info: BluetoothServiceInfoBleak) -> bool:
        """Paket auswerten; True bei gültigen Messwerten."""
        if (reading := parse(self.address, info.manufacturer_data)) is None:
            _LOGGER.debug("Paket verworfen: %s", info.manufacturer_data)
            return False
        if self._last_valid is None or info.time >= self._last_valid:
            self._last_valid = info.time
            self._reading = reading
        return True

    @callback
    def _async_is_fresh(self) -> bool:
        return (
            self._last_valid is not None
            and bluetooth.MONOTONIC_TIME() - self._last_valid
            <= STALE_AFTER.total_seconds()
        )

    @callback
    def _async_on_advertisement(
        self, info: BluetoothServiceInfoBleak, change: BluetoothChange
    ) -> None:
        """Neues Paket: Werte sofort übernehmen."""
        if self._async_process(info) and self._async_is_fresh():
            assert self._reading is not None
            self.async_set_updated_data(self._reading)

    async def _async_update_data(self) -> IamT1Reading:
        """Minütlich prüfen, ob die Werte noch frisch sind.

        HA meldet unveränderte Pakete nicht an Callbacks. Der Zeitstempel
        des letzten Empfangs muss deshalb hier abgefragt werden.
        """
        info = bluetooth.async_last_service_info(
            self.hass, self.address, connectable=False
        )
        if info is not None:
            self._async_process(info)
        if not self._async_is_fresh() or self._reading is None:
            raise UpdateFailed(
                f"Seit über {int(STALE_AFTER.total_seconds() // 60)} Minuten kein "
                f"gültiges Bluetooth-Paket von {self.address}"
            )
        return self._reading
