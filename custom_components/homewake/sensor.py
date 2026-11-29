"""Sensoren von HomeWake: Personen (ARCHITEKTUR.md 3.6)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import SUBENTRY_PERSON, SUBENTRY_RAUM
from .coordinator import HomeWakeConfigEntry, HomeWakeCoordinator
from .entity import (
    HomeWakeEntity,
    HomeWakePersonEntity,
    HomeWakeRaumEntity,
    entities_abgleichen,
)
from .logic.person import PersonStatus
from .logic.raum import RaumErgebnis

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeWakeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Sensoren pro Person und Raum an (am Gerät des Untereintrags)."""
    entities_abgleichen(hass, entry, async_add_entities, Platform.SENSOR, _entities)


def _entities(
    coordinator: HomeWakeCoordinator, subentry: ConfigSubentry
) -> list[HomeWakeEntity]:
    """Sensoren eines Untereintrags."""
    if subentry.subentry_type == SUBENTRY_RAUM:
        return [
            RaumWeckzeitSensor(coordinator, subentry, "weckzeit"),
            RaumWeckzeitMorgenSensor(coordinator, subentry, "weckzeit_morgen"),
            *(
                RaumZeitSensor(coordinator, subentry, schluessel)
                for schluessel in RAUM_ZEITEN
                if schluessel not in ("weckzeit", "weckzeit_morgen")
            ),
        ]
    if subentry.subentry_type == SUBENTRY_PERSON:
        return [
            NaechsterWeckerSensor(coordinator, subentry, "naechster_wecker"),
            NaechstesTagesendeSensor(coordinator, subentry, "naechstes_tagesende"),
            StatusSensor(coordinator, subentry, "status"),
        ]
    return []


class NaechsterWeckerSensor(HomeWakePersonEntity, SensorEntity):
    """Nächster Wecker der Person."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self) -> datetime | None:
        """Zeitpunkt des nächsten Weckers."""
        e = self.ergebnis
        return e.naechster_wecker if e else None


class NaechstesTagesendeSensor(HomeWakePersonEntity, SensorEntity):
    """Nächstes Tagesende der Person."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self) -> datetime | None:
        """Zeitpunkt des nächsten Tagesendes."""
        e = self.ergebnis
        return e.naechstes_tagesende if e else None


class StatusSensor(HomeWakePersonEntity, SensorEntity):
    """Status der Person für den nächsten Wecker (4.1, 4.4)."""

    _attr_device_class = SensorDeviceClass.ENUM
    # Schule und Ferienliste nicht bei jeder Statusänderung in den Verlauf
    _unrecorded_attributes = frozenset({"schule", "schulferien", "schulferien_stand"})

    @property
    def options(self) -> list[str]:
        """Mögliche Status-Werte."""
        return [status.value for status in PersonStatus]

    @property
    def native_value(self) -> str | None:
        """Status als Schlüssel (übersetzt über ``translation_key``)."""
        e = self.ergebnis
        return e.status.value if e else None

    @property
    def extra_state_attributes(self) -> Mapping[str, Any] | None:
        """Grund, Licht/Radio, Kandidat, Tagesbeginn/-ende heute/morgen (E16).

        Dazu Status, Grund und Licht/Radio-Wunsch für heute und morgen (Karte,
        E70, E96). Mit Schule
        zusätzlich Schule, geladene Ferien und Stand (E40, E41).
        """
        e = self.ergebnis
        if e is None:
            return None
        schule = self.coordinator.schul_anzeige(self._sid) or {}
        return schule | {
            "grund": e.grund,
            "licht": e.licht_radio.licht,
            "radio": e.licht_radio.radio,
            "kandidat": e.kandidat_tag.value,
            "tagesbeginn_heute": e.tagesbeginn_heute,
            "tagesende_heute": e.tagesende_heute,
            "tagesbeginn_morgen": e.tagesbeginn_morgen,
            "tagesende_morgen": e.tagesende_morgen,
            "status_heute": e.status_heute.value,
            "grund_heute": e.grund_heute,
            "status_morgen": e.status_morgen.value,
            "grund_morgen": e.grund_morgen,
            "licht_heute": e.licht_radio_heute.licht,
            "radio_heute": e.licht_radio_heute.radio,
            "licht_morgen": e.licht_radio_morgen.licht,
            "radio_morgen": e.licht_radio_morgen.radio,
        }


# ---------------------------------------------------------------- Räume


RAUM_ZEITEN: dict[str, Callable[[RaumErgebnis], datetime]] = {
    "weckzeit": lambda e: e.weckzeit,
    "tagesbeginn": lambda e: e.tagesbeginn,
    "tagesende": lambda e: e.tagesende,
    "weckzeit_morgen": lambda e: e.weckzeit_morgen,
    "tagesbeginn_morgen": lambda e: e.tagesbeginn_morgen,
    "tagesende_morgen": lambda e: e.tagesende_morgen,
}


class RaumZeitSensor(HomeWakeRaumEntity, SensorEntity):
    """Zeitpunkt eines Raums (heute bzw. morgen) laut ``RAUM_ZEITEN``."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(
        self,
        coordinator: HomeWakeCoordinator,
        subentry: ConfigSubentry,
        schluessel: str,
    ) -> None:
        """Wählt die Zeit-Funktion zum Schlüssel."""
        super().__init__(coordinator, subentry, schluessel)
        self._wert = RAUM_ZEITEN[schluessel]

    @property
    def native_value(self) -> datetime | None:
        """Zeitpunkt aus dem Raum-Ergebnis."""
        e = self.ergebnis
        return self._wert(e) if e else None


class RaumWeckzeitSensor(RaumZeitSensor):
    """Weckzeit des Raums heute, mit Personen, Licht/Radio und Quelle."""

    @property
    def extra_state_attributes(self) -> Mapping[str, Any] | None:
        """Personen, Weckende, Licht/Radio (Wunsch, geplant), Favorit, Quelle.

        Geplant = gewünscht und Gerät im Raum (3.7, E96).
        """
        e = self.ergebnis
        if e is None:
            return None
        licht, radio = self.coordinator.geplant(self._sid, licht=e.licht, radio=e.radio)
        return {
            "personen": list(e.personen),
            "weckende": list(e.weckende),
            "licht": e.licht,
            "radio": e.radio,
            "licht_geplant": licht,
            "radio_geplant": radio,
            "favorit": e.favorit,
            "quelle": e.quelle.value,
        }


class RaumWeckzeitMorgenSensor(RaumZeitSensor):
    """Weckzeit des Raums morgen, mit Licht/Radio (E96)."""

    @property
    def extra_state_attributes(self) -> Mapping[str, Any] | None:
        """Licht/Radio der Weckenden von morgen: Wunsch und geplant."""
        e = self.ergebnis
        if e is None:
            return None
        licht, radio = self.coordinator.geplant(
            self._sid, licht=e.licht_morgen, radio=e.radio_morgen
        )
        return {
            "licht": e.licht_morgen,
            "radio": e.radio_morgen,
            "licht_geplant": licht,
            "radio_geplant": radio,
        }
