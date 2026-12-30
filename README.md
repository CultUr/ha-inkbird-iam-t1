# INKBIRD IAM-T1 (passiv) für Home Assistant

Liest CO₂, Temperatur, Luftfeuchte und Luftdruck des INKBIRD IAM-T1 aus den Bluetooth-Advertisements. Es wird keine Verbindung zum Gerät aufgebaut.

Inoffizielles Projekt, ohne Verbindung zu INKBIRD.

## Wofür

Die offizielle Integration `inkbird` liest den IAM-T1 über eine aktive Bluetooth-Verbindung. Kommen darüber keine Messwerte an, etwa wegen des Bluetooth-Proxys, ist diese Integration eine Alternative.

## Voraussetzungen

- Home Assistant 2026.12 oder neuer
- Bluetooth-Adapter oder Bluetooth-Proxy in Reichweite
- Offizielle Integration `inkbird` für dieses Gerät entfernt und INKBIRD-App geschlossen. Bei bestehender Verbindung kamen im Test keine Advertisements an.
- Display auf °C

## Installation

1. Im Marketplace (früher HACS) dieses Repository als benutzerdefiniertes Repository hinzufügen, Kategorie **Integration**: `https://github.com/CultUr/ha-inkbird-iam-t1`
2. **INKBIRD IAM-T1 (passiv)** herunterladen und Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste** das gefundene Gerät einrichten. Der Name bestimmt die Entity-IDs.

## Sensoren

Beispiel mit dem Namen „Wohnen“:

| Entity | Einheit |
|---|---|
| `sensor.wohnen_co2` | ppm |
| `sensor.wohnen_temperatur` | °C |
| `sensor.wohnen_luftfeuchte` | % |
| `sensor.wohnen_luftdruck` | hPa |

Nach 15 Minuten ohne gültiges Paket werden die Sensoren `unavailable`.

## Datenformat

Herstellerdaten mit der ID `0x5431`, 16 Byte, Big Endian:

| Byte | Inhalt |
|---|---|
| 0 | wechselt, Bedeutung unbekannt |
| 1–6 | Bluetooth-Adresse |
| 7 | bisher immer `0x04`, Bedeutung unbekannt |
| 8–9 | Temperatur × 10 (°C) |
| 10–11 | Luftfeuchte × 10 (%) |
| 12–13 | CO₂ (ppm) |
| 14–15 | Luftdruck (hPa) |

## Einschränkungen

- Das Format wurde an einem einzelnen Gerät ermittelt.
- Minusgrade und °F sind nicht unterstützt.
- Unplausible Pakete werden verworfen: Temperatur außerhalb 0–50 °C, CO₂ außerhalb 300–10000 ppm, Luftdruck außerhalb 800–1100 hPa.
