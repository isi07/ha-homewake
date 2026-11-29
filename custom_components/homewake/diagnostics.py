"""Diagnose-Datei von HomeWake (Quality Scale ``diagnostics``).

Enthält Eintrag, Untereinträge, Speicher, das letzte Ergebnis, den Stand der
Hintergrund-Abrufe und des Schaltens (offene Aus-Aufträge, Geräte im erneuten
Versuch, gezählt pro Raum). Namen von Personen und Räumen, Bereiche, Geräte,
Urlaubskalender und Schule stehen lesbar darin, damit sich die Datei zur
Fehlersuche eignet (E94); vom Urlaub erscheinen nur heute und morgen (E49).
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import HomeWakeConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: HomeWakeConfigEntry
) -> dict[str, Any]:
    """Diagnose-Daten eines HomeWake-Eintrags (Urlaub nur heute und morgen)."""
    return entry.runtime_data.diagnose()
