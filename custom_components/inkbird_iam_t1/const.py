"""Konstanten für INKBIRD IAM-T1 (passiv)."""

from datetime import timedelta

DOMAIN = "inkbird_iam_t1"

# Ohne neues Bluetooth-Paket werden die Sensoren danach "unavailable".
STALE_AFTER = timedelta(minutes=15)
CHECK_INTERVAL = timedelta(seconds=60)
