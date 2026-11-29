"""Gemeinsame Basis der HomeWake-Entities (ARCHITEKTUR.md 3.8, 5.4)."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from homeassistant.config_entries import ConfigEntryState, ConfigSubentry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME
from .coordinator import HomeWakeConfigEntry, HomeWakeCoordinator
from .logic.person import PersonErgebnis
from .logic.raum import RaumErgebnis


class HomeWakeEntity(CoordinatorEntity[HomeWakeCoordinator]):
    """Entity eines Untereintrags: ein Gerät pro Person bzw. Raum.

    Anzeigename = Gerätename + Entity-Name aus der Übersetzung; die Entity-ID
    erzeugt HA daraus (ARCHITEKTUR.md 3.8). unique_id: ``<Untereintrag>_<Schlüssel>``.
    """

    _attr_has_entity_name = True
    _modell = ""

    def __init__(
        self,
        coordinator: HomeWakeCoordinator,
        subentry: ConfigSubentry,
        schluessel: str,
    ) -> None:
        """Verbindet die Entity mit Coordinator und Untereintrag."""
        super().__init__(coordinator)
        self._sid = subentry.subentry_id
        self._attr_translation_key = schluessel
        self._attr_unique_id = f"{subentry.subentry_id}_{schluessel}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, subentry.subentry_id)},
            name=subentry.title,
            manufacturer=NAME,
            model=self._modell,
            entry_type=DeviceEntryType.SERVICE,
        )


class HomeWakePersonEntity(HomeWakeEntity):
    """Entity einer Person."""

    _modell = "Person"

    @property
    def ergebnis(self) -> PersonErgebnis | None:
        """Ergebnis dieser Person aus dem letzten Lauf (None = nicht berechnet)."""
        return self.coordinator.data.personen.get(self._sid)

    @property
    def available(self) -> bool:
        """Verfügbar, wenn der Coordinator lief und die Person berechnet wurde."""
        return super().available and self.ergebnis is not None


class HomeWakeRaumEntity(HomeWakeEntity):
    """Entity eines Raums."""

    _modell = "Raum"

    @property
    def ergebnis(self) -> RaumErgebnis | None:
        """Ergebnis dieses Raums aus dem letzten Lauf (None = nicht berechnet)."""
        return self.coordinator.data.raeume.get(self._sid)

    @property
    def available(self) -> bool:
        """Verfügbar, wenn der Coordinator lief und der Raum berechnet wurde."""
        return super().available and self.ergebnis is not None


def signal_struktur(entry_id: str) -> str:
    """Dispatcher-Signal „Personen/Räume angelegt, gelöscht oder geändert“ (E97)."""
    return f"{DOMAIN}_struktur_{entry_id}"


type EntitiesFuer = Callable[
    [HomeWakeCoordinator, ConfigSubentry], Sequence[HomeWakeEntity]
]


@callback
def entities_abgleichen(
    hass: HomeAssistant,
    entry: HomeWakeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    plattform: Platform,
    entities_fuer: EntitiesFuer,
) -> None:
    """Entities einer Plattform beim Einrichten und bei jeder Änderung abgleichen.

    ``entities_fuer`` liefert die Entities, die ein Untereintrag gerade haben
    soll (z. B. die Taste nur mit Aktorik). Neue werden mit
    ``config_subentry_id`` angelegt, ohne HomeWake neu zu laden (E97).
    Einträge dieser Plattform in der Entity-Registry, die ein Untereintrag
    nicht mehr haben soll, werden entfernt (5.4), auch solche aus der Zeit vor
    einem Neustart. Gelöschte Untereinträge räumt HA selbst ab.
    """
    angelegt: set[str] = set()  # unique_ids, die diese Plattform angelegt hat

    @callback
    def _abgleichen() -> None:
        coordinator = entry.runtime_data
        ent_reg = er.async_get(hass)
        vorhanden = [
            eintrag
            for eintrag in er.async_entries_for_config_entry(ent_reg, entry.entry_id)
            if eintrag.domain == plattform and eintrag.platform == DOMAIN
        ]
        soll_alle: set[str] = set()
        for sid, subentry in entry.subentries.items():
            soll = list(entities_fuer(coordinator, subentry))
            soll_alle.update(str(e.unique_id) for e in soll)
            if neu := [e for e in soll if e.unique_id not in angelegt]:
                angelegt.update(str(e.unique_id) for e in neu)
                async_add_entities(neu, config_subentry_id=sid)
        for eintrag in vorhanden:
            if (
                eintrag.config_subentry_id in entry.subentries
                and eintrag.unique_id not in soll_alle
            ):
                ent_reg.async_remove(eintrag.entity_id)
        angelegt.intersection_update(soll_alle)

    @callback
    def _geaendert() -> None:
        """Signal: nur abgleichen, solange HomeWake geladen ist."""
        if entry.state is ConfigEntryState.LOADED:
            _abgleichen()

    _abgleichen()
    entry.async_on_unload(
        async_dispatcher_connect(hass, signal_struktur(entry.entry_id), _geaendert)
    )
