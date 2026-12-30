"""Dekodierung der Advertisements des INKBIRD IAM-T1.

Aufbau der Herstellerdaten (16 Byte, Hersteller-ID 0x5431), ermittelt an
einem Gerät (zeitgleicher Abgleich mit dem Display steht noch aus):

    Byte 0      wechselt, Bedeutung unbekannt
    Byte 1-6    Bluetooth-Adresse des Geräts
    Byte 7      bisher immer 0x04, Bedeutung unbekannt
    Byte 8-9    Temperatur  * 10 (°C)
    Byte 10-11  Luftfeuchte * 10 (%)
    Byte 12-13  CO2 (ppm)
    Byte 14-15  Luftdruck (hPa)

Wie das Gerät Minusgrade oder °F überträgt, ist nicht bekannt. Werte
außerhalb der Grenzen unten verwerfen deshalb das ganze Paket.
"""

from collections.abc import Mapping
from dataclasses import dataclass

MANUFACTURER_ID = 0x5431
PAYLOAD_LENGTH = 16


@dataclass(frozen=True, slots=True)
class IamT1Reading:
    """Ein vollständiger Messwertsatz."""

    co2: int
    temperature: float
    humidity: float
    pressure: int


def parse(address: str, manufacturer_data: Mapping[int, bytes]) -> IamT1Reading | None:
    """Messwerte dekodieren; None, wenn das Paket nicht passt."""
    payload = manufacturer_data.get(MANUFACTURER_ID)
    if payload is None or len(payload) != PAYLOAD_LENGTH:
        return None
    if payload[1:7].hex() != address.replace(":", "").lower():
        return None

    reading = IamT1Reading(
        temperature=int.from_bytes(payload[8:10], "big") / 10,
        humidity=int.from_bytes(payload[10:12], "big") / 10,
        co2=int.from_bytes(payload[12:14], "big"),
        pressure=int.from_bytes(payload[14:16], "big"),
    )
    if not (
        0 <= reading.temperature <= 50
        and 0 < reading.humidity <= 100
        and 300 <= reading.co2 <= 10000
        and 800 <= reading.pressure <= 1100
    ):
        return None
    return reading
