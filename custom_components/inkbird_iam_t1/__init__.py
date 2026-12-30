"""INKBIRD IAM-T1 über passive Bluetooth-Advertisements."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import IamT1ConfigEntry, IamT1Coordinator

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: IamT1ConfigEntry) -> bool:
    """Eintrag einrichten."""
    coordinator = IamT1Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    coordinator.async_start()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: IamT1ConfigEntry) -> bool:
    """Eintrag entladen."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
