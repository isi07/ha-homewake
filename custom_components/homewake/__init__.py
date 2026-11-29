"""HomeWake: Wecker fürs Zuhause in Home Assistant."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import slugify

from .const import CONF_LAUTSPRECHER, CONF_LICHTER, DOMAIN
from .coordinator import STORE_VERSION, HomeWakeConfigEntry, HomeWakeCoordinator
from .entity import signal_struktur
from .logic.entity_ids import umbenannte_entity_id

_LOGGER = logging.getLogger(__name__)

# Nur über die UI einzurichten (kein YAML)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

# Gebaute Dashboard-Karte, mitgeliefert und von HomeWake angemeldet (E68, E69)
KARTE_URL = "/homewake/homewake-card.js"
KARTE_DATEI = Path(__file__).parent / "frontend" / "homewake-card.js"

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TIME,
]


def _struktur(entry: HomeWakeConfigEntry) -> dict[str, tuple[str, str, Any, bool]]:
    """Untereinträge mit Typ, Titel, Lautsprecher und ob Lichter eingetragen sind.

    Ändert sich das, passt HomeWake Geräte und Entities an, ohne neu zu laden
    (5.4, E97): z. B. die Taste „Wecken beenden“ beim ersten Licht.
    """
    return {
        sid: (
            sub.subentry_type,
            sub.title,
            sub.data.get(CONF_LAUTSPRECHER),
            bool(sub.data.get(CONF_LICHTER)),
        )
        for sid, sub in entry.subentries.items()
    }


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Beim Start von HA einmal: die Dashboard-Karte anmelden (E69)."""
    await _karte_anmelden(hass)
    return True


def _pruefsumme(datei: Path) -> str | None:
    """Kurze Prüfsumme der Datei; None, wenn sie fehlt (läuft im Executor)."""
    try:
        return hashlib.sha256(datei.read_bytes()).hexdigest()[:12]
    except OSError:
        return None


async def _karte_anmelden(hass: HomeAssistant) -> None:
    """Karte als statische Datei bereitstellen und als Zusatz-Modul laden lassen.

    Die Prüfsumme in der Adresse sorgt dafür, dass der Browser nach einem
    Update die neue Fassung lädt statt der zwischengespeicherten. Fehlt die
    Datei, läuft HomeWake ohne Karte weiter.
    """
    pruefsumme = await hass.async_add_executor_job(_pruefsumme, KARTE_DATEI)
    if pruefsumme is None:
        _LOGGER.warning("Dashboard-Karte fehlt: %s", KARTE_DATEI)
        return
    await hass.http.async_register_static_paths(
        [StaticPathConfig(KARTE_URL, str(KARTE_DATEI), cache_headers=True)]
    )
    add_extra_js_url(hass, f"{KARTE_URL}?v={pruefsumme}")


async def async_setup_entry(hass: HomeAssistant, entry: HomeWakeConfigEntry) -> bool:
    """Richtet HomeWake aus einem Config-Eintrag ein."""
    coordinator = HomeWakeCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    stand = _struktur(entry)

    async def _geaendert(hass: HomeAssistant, entry: HomeWakeConfigEntry) -> None:
        """Neu/entfernt/umbenannt → anpassen; sonst nur neu rechnen (E97).

        Der gemerkte Stand wird vor dem ersten ``await`` ersetzt: Kommen zwei
        Änderungen schnell nacheinander, sieht die zweite schon den neuen
        Stand und legt nichts doppelt an. Kommt eine Strukturänderung, während
        HomeWake noch einrichtet, wird einmal neu geladen (HA wartet damit bis
        zum Ende des Einrichtens), damit sie nicht verloren geht.
        """
        nonlocal stand
        alt, stand = stand, _struktur(entry)
        if entry.state is ConfigEntryState.SETUP_IN_PROGRESS and alt != stand:
            hass.config_entries.async_schedule_reload(entry.entry_id)
            return
        if entry.state is not ConfigEntryState.LOADED:
            return
        if alt == stand:
            await coordinator.async_request_refresh()
            return
        if weg := alt.keys() - stand.keys():
            coordinator.untereintraege_weg(weg)
        for sid in alt.keys() & stand.keys():
            if (alter_titel := alt[sid][1]) != (neuer_titel := stand[sid][1]):
                _umbenennen(hass, entry, sid, alter_titel, neuer_titel)
                coordinator.hinweise_umbenennen(sid, alter_titel, neuer_titel)
        # Erst rechnen, dann anlegen: Neue Entities haben sofort ihre Werte.
        await coordinator.async_refresh()
        if entry.state is ConfigEntryState.LOADED:  # nicht inzwischen entladen
            async_dispatcher_send(hass, signal_struktur(entry.entry_id))

    entry.async_on_unload(entry.add_update_listener(_geaendert))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


@callback
def _umbenennen(
    hass: HomeAssistant, entry: HomeWakeConfigEntry, sid: str, alt: str, neu: str
) -> None:
    """Gerät und Entity-IDs eines umbenannten Untereintrags anpassen (E97).

    Der Gerätename folgt immer; hat der Nutzer in HA einen eigenen Namen
    vergeben, bleibt der sichtbar, und die Entity-IDs bleiben ebenfalls. Sonst
    bekommen IDs, die noch mit dem Teil aus dem alten Namen beginnen, den aus
    dem neuen (auch deaktivierte). Selbst geänderte IDs und solche, deren neue
    ID schon vergeben ist, bleiben (Hinweis im Log).
    """
    dev_reg = dr.async_get(hass)
    geraet = dev_reg.async_get_device_by_identifier((DOMAIN, sid), entry.entry_id)
    if geraet is None:
        return
    dev_reg.async_update_device(geraet.id, name=neu)
    if geraet.name_by_user:
        _LOGGER.info(
            "%s umbenannt in %s; eigener Gerätename %s und Entity-IDs bleiben",
            alt,
            neu,
            geraet.name_by_user,
        )
        return
    ent_reg = er.async_get(hass)
    alt_slug, neu_slug = slugify(alt), slugify(neu)
    for eintrag in er.async_entries_for_device(
        ent_reg, geraet.id, include_disabled_entities=True
    ):
        if eintrag.config_entry_id != entry.entry_id:
            continue
        ziel = umbenannte_entity_id(eintrag.entity_id, alt_slug, neu_slug)
        if ziel is None:
            if alt_slug != neu_slug:
                _LOGGER.info(
                    "Entity-ID %s passt nicht zum alten Namen %s und bleibt",
                    eintrag.entity_id,
                    alt,
                )
            continue
        if ent_reg.async_is_registered(ziel) or not hass.states.async_available(ziel):
            _LOGGER.warning(
                "Entity-ID %s bleibt: %s ist schon vergeben", eintrag.entity_id, ziel
            )
            continue
        try:
            ent_reg.async_update_entity(eintrag.entity_id, new_entity_id=ziel)
        except ValueError as err:
            _LOGGER.warning(
                "Entity-ID %s bleibt, %s nicht möglich: %s",
                eintrag.entity_id,
                ziel,
                err,
            )


async def async_unload_entry(hass: HomeAssistant, entry: HomeWakeConfigEntry) -> bool:
    """Entlädt einen HomeWake-Config-Eintrag."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: HomeWakeConfigEntry) -> None:
    """Löscht beim Entfernen von HomeWake auch seine Speicherdatei (5.3)."""
    store: Store[dict[str, Any]] = Store(
        hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}"
    )
    await store.async_remove()
