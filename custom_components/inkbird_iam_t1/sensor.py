"""Sensoren des INKBIRD IAM-T1."""

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfPressure,
    UnitOfRatio,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .coordinator import IamT1ConfigEntry, IamT1Coordinator
from .parser import IamT1Reading

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class IamT1SensorDescription(SensorEntityDescription):
    """Beschreibung mit Zugriff auf den Messwert."""

    object_id: str
    value_fn: Callable[[IamT1Reading], float | int]


SENSORS = (
    IamT1SensorDescription(
        key="co2",
        translation_key="co2",
        object_id="co2",
        device_class=SensorDeviceClass.CO2,
        native_unit_of_measurement=UnitOfRatio.PARTS_PER_MILLION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda reading: reading.co2,
    ),
    IamT1SensorDescription(
        key="temperature",
        translation_key="temperature",
        object_id="temperatur",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda reading: reading.temperature,
    ),
    IamT1SensorDescription(
        key="humidity",
        translation_key="humidity",
        object_id="luftfeuchte",
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda reading: reading.humidity,
    ),
    IamT1SensorDescription(
        key="pressure",
        translation_key="pressure",
        object_id="luftdruck",
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        native_unit_of_measurement=UnitOfPressure.HPA,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda reading: reading.pressure,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IamT1ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Sensoren anlegen."""
    async_add_entities(
        IamT1Sensor(entry.runtime_data, description) for description in SENSORS
    )


class IamT1Sensor(CoordinatorEntity[IamT1Coordinator], SensorEntity):
    """Ein Messwert des IAM-T1."""

    _attr_has_entity_name = True
    entity_description: IamT1SensorDescription

    def __init__(
        self, coordinator: IamT1Coordinator, description: IamT1SensorDescription
    ) -> None:
        """Sensor anlegen."""
        super().__init__(coordinator)
        self.entity_description = description
        name = coordinator.config_entry.title
        self._attr_unique_id = f"{coordinator.address}-{description.key}"
        self.entity_id = f"sensor.{slugify(name)}_{description.object_id}"
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, coordinator.address)},
            name=name,
            manufacturer="INKBIRD",
            model="IAM-T1",
        )

    @property
    def native_value(self) -> float | int:
        """Aktueller Messwert."""
        return self.entity_description.value_fn(self.coordinator.data)
