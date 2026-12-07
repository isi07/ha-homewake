"""Änderungen an Personen und Räumen ohne Neuladen (E97, ARCHITEKTUR.md 5.4).

Neue Untereinträge bekommen Gerät und Entities, gelöschte räumt HomeWake auf,
umbenannte ändern Gerätename und (automatisch erzeugte) Entity-IDs. Dabei wird
HomeWake nie neu geladen: Die übrigen Entities bleiben verfügbar.
"""

from __future__ import annotations

import logging
from collections.abc import Generator
from types import MappingProxyType
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import (
    ConfigEntryState,
    ConfigSubentry,
    ConfigSubentryDataWithId,
)
from homeassistant.const import (
    EVENT_HOMEASSISTANT_STARTED,
    EVENT_STATE_CHANGED,
    STATE_UNAVAILABLE,
)
from homeassistant.core import CoreState, Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant.common import MockConfigEntry

from custom_components.homewake import _umbenennen
from custom_components.homewake.const import DOMAIN
from tests.test_hinweise import daten_aendern
from tests.test_person_sensoren import PLAN, einrichten, entity_id, person, vorspulen
from tests.test_raum_sensoren import RAUM_PLAN, optionen, raum, waehle_raum
from tests.test_schalten import (
    FAVORITEN,
    LAUTSPRECHER,
    LICHT,
    WINTER,
    aufbau,
    mitschreiben,
    namen,
    tag,
)

LAUTSPRECHER2 = "media_player.test_lautsprecher"

# Entities pro Untereintrag (unique_id-Schlüssel je Plattform)
PERSON_ENTITIES = {
    "sensor": ("naechster_wecker", "naechstes_tagesende", "status"),
    "binary_sensor": ("wach",),
    "select": ("raum", "favorit"),
    "switch": (
        "ausnahme",
        "licht_zeitplan",
        "radio_zeitplan",
        "licht_standard",
        "radio_standard",
        "licht_ausnahme",
        "radio_ausnahme",
    ),
    "time": ("ausnahme_zeit",),
}
RAUM_ENTITIES = {
    "sensor": (
        "weckzeit",
        "tagesbeginn",
        "tagesende",
        "weckzeit_morgen",
        "tagesbeginn_morgen",
        "tagesende_morgen",
    ),
    "binary_sensor": ("wach", "tag"),
    "button": ("tag_beginnen", "tag_beenden"),
}


@pytest.fixture
def neuladen(hass: HomeAssistant) -> Generator[MagicMock]:
    """Merkt sich jedes geplante Neuladen von HomeWake (soll nie passieren)."""
    with patch.object(hass.config_entries, "async_schedule_reload") as mock:
        yield mock


def ausfaelle(hass: HomeAssistant) -> list[str]:
    """Schreibt mit, welche Entities „nicht verfügbar“ werden."""
    liste: list[str] = []

    @callback
    def _merken(event: Event[Any]) -> None:
        neu = event.data["new_state"]
        if neu is not None and neu.state == STATE_UNAVAILABLE:
            liste.append(event.data["entity_id"])

    hass.bus.async_listen(EVENT_STATE_CHANGED, _merken)
    return liste


def entities_von(hass: HomeAssistant, entry: MockConfigEntry, sid: str) -> list[str]:
    """Entity-IDs eines Untereintrags laut Registry (auch deaktivierte)."""
    return sorted(
        e.entity_id
        for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if e.config_subentry_id == sid
    )


def geraet(hass: HomeAssistant, sid: str) -> dr.DeviceEntry | None:
    """Gerät eines Untereintrags (gleich, zu welchem Eintrag)."""
    treffer = dr.async_get(hass).async_get_devices(identifiers={(DOMAIN, sid)})
    return next(iter(treffer), None)


def neu(
    entry: MockConfigEntry, hass: HomeAssistant, daten: ConfigSubentryDataWithId
) -> None:
    """Untereintrag hinzufügen wie der Dialog „Person/Raum hinzufügen“."""
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType(daten["data"]),
            subentry_type=daten["subentry_type"],
            title=daten["title"],
            unique_id=None,
            subentry_id=daten["subentry_id"],
        ),
    )


def umbenennen(
    hass: HomeAssistant, entry: MockConfigEntry, sid: str, titel: str
) -> None:
    """Titel eines Untereintrags ändern (wie der Konfigurieren-Dialog)."""
    hass.config_entries.async_update_subentry(entry, entry.subentries[sid], title=titel)


def pruefe_entities(
    hass: HomeAssistant, sid: str, schluessel: dict[str, tuple[str, ...]]
) -> None:
    """Alle erwarteten Entities sind da und haben einen Wert."""
    for domain, keys in schluessel.items():
        for key in keys:
            state = hass.states.get(entity_id(hass, domain, sid, key))
            assert state is not None, f"{domain} {key} fehlt"
            assert state.state != STATE_UNAVAILABLE, f"{domain} {key} nicht verfügbar"


# ---------------------------------------------------------------- 1. Angelegt


async def test_neue_person_ohne_neuladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Neue Person: Gerät und alle Entities sofort da, die übrigen bleiben verfügbar."""
    entry = await einrichten(
        hass, freezer, person("p1", "Vater"), raum("r1", "Schlafzimmer")
    )
    await waehle_raum(hass, "p1", "Schlafzimmer")
    vorher = entities_von(hass, entry, "p1") + entities_von(hass, entry, "r1")
    weg = ausfaelle(hass)

    neu(entry, hass, person("p2", "Mutter"))
    await hass.async_block_till_done()

    neuladen.assert_not_called()
    assert weg == []
    assert entry.state is ConfigEntryState.LOADED
    pruefe_entities(hass, "p2", PERSON_ENTITIES)
    assert len(entities_von(hass, entry, "p2")) == 14
    nummer2 = geraet(hass, "p2")
    assert nummer2 is not None
    assert nummer2.name == "Mutter"
    # Bestehendes unverändert, Zustand der anderen Person bleibt
    assert entities_von(hass, entry, "p1") + entities_von(hass, entry, "r1") == vorher
    assert hass.states.get(entity_id(hass, "select", "p1", "raum")).state == (  # type: ignore[union-attr]
        "Schlafzimmer"
    )
    # Die neue Person kann gleich einen Raum wählen und wird gerechnet
    await waehle_raum(hass, "p2", "Schlafzimmer")
    assert hass.states.get(entity_id(hass, "sensor", "p2", "status")).state == (  # type: ignore[union-attr]
        "werktag"
    )


async def test_neuer_raum_ohne_neuladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Neuer Raum mit Licht und Lautsprecher: alles da, wählbar, Taste und Favorit."""
    hass.states.async_set(LICHT, "off")
    hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": FAVORITEN})
    entry = await einrichten(
        hass, freezer, person("p1", "Vater"), raum("r1", "Schlafzimmer")
    )
    weg = ausfaelle(hass)

    neu(entry, hass, raum("r2", "Bad", lichter=[LICHT], lautsprecher=LAUTSPRECHER))
    await hass.async_block_till_done()

    neuladen.assert_not_called()
    assert weg == []
    pruefe_entities(
        hass,
        "r2",
        RAUM_ENTITIES
        | {
            "button": ("tag_beginnen", "tag_beenden", "wecken_beenden"),
            "select": ("standard_favorit",),
        },
    )
    assert len(entities_von(hass, entry, "r2")) == 12
    assert optionen(hass, "p1") == ["kein_raum", "Bad", "Schlafzimmer"]


async def test_neuer_raum_ohne_aktorik_ohne_taste_und_favorit(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Ohne Licht und Lautsprecher kein „Wecken beenden“ und kein Standard-Favorit.

    Die Tasten „Tag beginnen“ und „Tag beenden“ hat jeder Raum (E107).
    """
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    neu(entry, hass, raum("r1", "Flur"))
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    assert len(entities_von(hass, entry, "r1")) == 10


# ---------------------------------------------------------------- 2. Gelöscht


async def test_person_loeschen_raeumt_hinweise_auf(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Gelöschte Person: Gerät, Entities und ihre Hinweise sind weg, ohne Neuladen."""
    entry = await einrichten(
        hass,
        freezer,
        person("p1", "Kaputt", zeitplan={}),
        person("p2", "Vater"),
        person("p3", "Mutter"),
        raum("r1", "Schlafzimmer"),
    )
    await waehle_raum(hass, "p2", "Schlafzimmer")
    assert hass.config_entries.async_remove_subentry(entry, "r1")
    await hass.async_block_till_done()
    issues = ir.async_get(hass)
    assert issues.async_get_issue(DOMAIN, "zeitplan_ungueltig_p1") is not None
    assert issues.async_get_issue(DOMAIN, "raum_verloren_p2") is not None
    weg = ausfaelle(hass)

    assert hass.config_entries.async_remove_subentry(entry, "p1")
    assert hass.config_entries.async_remove_subentry(entry, "p2")
    await hass.async_block_till_done()

    neuladen.assert_not_called()
    assert weg == []
    assert issues.async_get_issue(DOMAIN, "zeitplan_ungueltig_p1") is None
    assert issues.async_get_issue(DOMAIN, "raum_verloren_p2") is None
    assert entities_von(hass, entry, "p1") == []
    assert entities_von(hass, entry, "p2") == []
    assert geraet(hass, "p1") is None
    assert geraet(hass, "p2") is None
    pruefe_entities(hass, "p3", PERSON_ENTITIES)
    diag = entry.runtime_data.diagnose()
    assert diag["hinweise"]["zeitplan_ungueltig"] == []
    assert diag["hinweise"]["raum_verloren"] == []


async def test_raum_loeschen_beendet_seine_versuche(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Gelöschter Raum: Person ohne Raum, Versuche enden, Aus-Auftrag läuft weiter."""
    aufrufe = mitschreiben(hass)
    entry = await aufbau(hass, freezer)
    hass.states.async_set(LICHT, "unavailable")
    await vorspulen(hass, freezer, tag(WINTER, "06:15:00"))
    assert "media_player.media_play" in namen(aufrufe)
    assert "light.turn_on" not in namen(aufrufe)

    assert hass.config_entries.async_remove_subentry(entry, "r1")
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    assert hass.states.get(entity_id(hass, "select", "p1", "raum")).state == (  # type: ignore[union-attr]
        "kein_raum"
    )
    assert ir.async_get(hass).async_get_issue(DOMAIN, "raum_verloren_p1") is not None
    assert geraet(hass, "r1") is None

    # Das Licht kommt zurück: Der gelöschte Raum schaltet es nicht mehr ein.
    hass.states.async_set(LICHT, "off")
    await vorspulen(hass, freezer, tag(WINTER, "06:16:00"))
    assert "light.turn_on" not in namen(aufrufe)
    # Das Radio geht trotzdem zur Aus-Zeit aus (5.4).
    aufrufe.clear()
    await vorspulen(hass, freezer, tag(WINTER, "07:00:00"))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert namen(aufrufe) == ["media_player.media_stop"]


async def test_versuche_anderer_raeume_laufen_weiter(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Eine Änderung an einem anderen Untereintrag bricht keine Versuche ab (E97)."""
    aufrufe = mitschreiben(hass)
    entry = await aufbau(hass, freezer)
    hass.states.async_set(LICHT, "unavailable")
    await vorspulen(hass, freezer, tag(WINTER, "06:15:00"))
    neu(entry, hass, raum("r2", "Bad"))
    await hass.async_block_till_done()
    umbenennen(hass, entry, "p1", "Papa")
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    hass.states.async_set(LICHT, "off")
    await vorspulen(hass, freezer, tag(WINTER, "06:16:00"))
    assert namen(aufrufe).count("light.turn_on") == 1


async def test_nachholen_fuer_geloeschten_raum_ohne_fehler(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Beim Booten nachzuholendes Wecken eines inzwischen gelöschten Raums: nichts."""
    aufrufe = mitschreiben(hass)
    entry = await aufbau(hass, freezer)
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.move_to(tag(WINTER, "06:20:00"))
    hass.set_state(CoreState.starting)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.config_entries.async_remove_subentry(entry, "r1")
    await hass.async_block_till_done()
    hass.set_state(CoreState.running)
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STARTED)
    await hass.async_block_till_done()
    assert aufrufe == []
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR]


# ---------------------------------------------------------------- 3. Umbenannt


async def test_raum_umbenennen_benennt_geraet_und_ids_um(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Gerätename und Entity-IDs folgen dem neuen Namen; die Werte bleiben."""
    hass.states.async_set(LICHT, "off")
    entry = await einrichten(
        hass,
        freezer,
        person("p1", "Vater"),
        raum("r1", "Schlafzimmer", lichter=[LICHT]),
    )
    await waehle_raum(hass, "p1", "Schlafzimmer")
    alt = entities_von(hass, entry, "r1")
    assert all(eid.split(".")[1].startswith("schlafzimmer_") for eid in alt)
    werte = {eid: hass.states.get(eid).state for eid in alt}  # type: ignore[union-attr]
    weg = ausfaelle(hass)

    umbenennen(hass, entry, "r1", "OG Schlafzimmer")
    await hass.async_block_till_done()

    neuladen.assert_not_called()
    assert weg == []
    nummer = geraet(hass, "r1")
    assert nummer is not None
    assert nummer.name == "OG Schlafzimmer"
    neu_ids = entities_von(hass, entry, "r1")
    erwartet = sorted(
        eid.replace(".schlafzimmer_", ".og_schlafzimmer_", 1) for eid in alt
    )
    assert neu_ids == erwartet
    for eid in alt:
        assert hass.states.get(eid) is None
        neu_eid = eid.replace(".schlafzimmer_", ".og_schlafzimmer_", 1)
        state = hass.states.get(neu_eid)
        assert state is not None
        assert state.state == werte[eid]
        assert state.attributes["friendly_name"].startswith("OG Schlafzimmer")
    assert hass.states.get(entity_id(hass, "select", "p1", "raum")).state == (  # type: ignore[union-attr]
        "OG Schlafzimmer"
    )
    assert "OG Schlafzimmer" in optionen(hass, "p1")


async def test_umbenennen_laesst_eigene_und_vergebene_ids(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Selbst geänderte IDs und IDs, deren neuer Name vergeben ist, bleiben."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    ent_reg = er.async_get(hass)
    weckzeit = entity_id(hass, "sensor", "r1", "weckzeit")
    ent_reg.async_update_entity(weckzeit, new_entity_id="sensor.mein_wecker")
    tag_eid = entity_id(hass, "binary_sensor", "r1", "tag")
    wach_eid = entity_id(hass, "binary_sensor", "r1", "wach")
    besetzt_state = tag_eid.replace(".flur_", ".bad_", 1)
    besetzt_registry = wach_eid.replace(".flur_", ".bad_", 1)
    hass.states.async_set(besetzt_state, "on")  # z. B. eine YAML-Entity
    ent_reg.async_get_or_create(
        "binary_sensor",
        "test",
        "fremd",
        suggested_object_id=besetzt_registry.split(".")[1],
    )
    await hass.async_block_till_done()

    umbenennen(hass, entry, "r1", "Bad")
    await hass.async_block_till_done()

    assert entity_id(hass, "sensor", "r1", "weckzeit") == "sensor.mein_wecker"
    assert entity_id(hass, "binary_sensor", "r1", "tag") == tag_eid
    assert entity_id(hass, "binary_sensor", "r1", "wach") == wach_eid
    assert entity_id(hass, "sensor", "r1", "tagesende").startswith("sensor.bad_")
    assert tag_eid in caplog.text
    assert wach_eid in caplog.text


async def test_umbenennen_auch_deaktivierte_entities(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Deaktivierte Entities bekommen ebenfalls die neue ID."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    ent_reg = er.async_get(hass)
    morgen = entity_id(hass, "sensor", "r1", "tagesende_morgen")
    ent_reg.async_update_entity(morgen, disabled_by=er.RegistryEntryDisabler.USER)
    await hass.async_block_till_done()
    umbenennen(hass, entry, "r1", "Diele")
    await hass.async_block_till_done()
    neu_eid = entity_id(hass, "sensor", "r1", "tagesende_morgen")
    assert neu_eid == morgen.replace(".flur_", ".diele_", 1)
    eintrag = ent_reg.async_get(neu_eid)
    assert eintrag is not None
    assert eintrag.disabled_by is er.RegistryEntryDisabler.USER


async def test_umbenennen_mit_eigenem_geraetenamen_laesst_ids(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Gerät in HA selbst benannt: Name und Entity-IDs bleiben (E97)."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    nummer = geraet(hass, "p1")
    assert nummer is not None
    dr.async_get(hass).async_update_device(nummer.id, name_by_user="Papa")
    alt = entities_von(hass, entry, "p1")
    umbenennen(hass, entry, "p1", "Vati")
    await hass.async_block_till_done()
    assert entities_von(hass, entry, "p1") == alt
    nummer = geraet(hass, "p1")
    assert nummer is not None
    assert nummer.name_by_user == "Papa"
    assert nummer.name == "Vati"  # sichtbar erst, wenn „Papa“ gelöscht wird


async def test_umbenennen_beschriftet_hinweise_neu(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Hinweise zeigen den neuen Namen; ein „Ignorieren“ bleibt erhalten."""
    entry = await aufbau(hass, freezer, lichter=["light.weg"])
    issues = ir.async_get(hass)
    assert issues.async_get_issue(DOMAIN, "geraet_fehlt_r1") is not None
    ir.async_ignore_issue(hass, DOMAIN, "geraet_fehlt_r1", ignore=True)

    umbenennen(hass, entry, "r1", "Elternzimmer")
    await hass.async_block_till_done()

    issue = issues.async_get_issue(DOMAIN, "geraet_fehlt_r1")
    assert issue is not None
    assert (issue.translation_placeholders or {})["raum"] == "Elternzimmer"
    assert issue.dismissed_version is not None


async def test_person_umbenennen_beschriftet_raum_verloren_neu(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Hinweis „Raum verloren“ einer umbenannten Person zeigt den neuen Namen."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"), raum("r1", "Flur"))
    await waehle_raum(hass, "p1", "Flur")
    assert hass.config_entries.async_remove_subentry(entry, "r1")
    await hass.async_block_till_done()
    alt = entities_von(hass, entry, "p1")
    umbenennen(hass, entry, "p1", "Papa")
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, "raum_verloren_p1")
    assert issue is not None
    assert (issue.translation_placeholders or {})["person"] == "Papa"
    assert entities_von(hass, entry, "p1") == sorted(
        e.replace(".vater_", ".papa_", 1) for e in alt
    )


async def test_raum_umbenennen_beschriftet_favorit_hinweis_der_person_neu(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """„Favorit fehlt“ einer Person nennt den neuen Raumnamen, ohne neue Warnung."""
    entry = await aufbau(hass, freezer, favorit="SWR3")
    hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": ["hr3"]})
    await hass.async_block_till_done()
    issues = ir.async_get(hass)
    assert issues.async_get_issue(DOMAIN, "favorit_fehlt_p1") is not None
    caplog.clear()
    umbenennen(hass, entry, "r1", "Elternzimmer")
    await hass.async_block_till_done()
    issue = issues.async_get_issue(DOMAIN, "favorit_fehlt_p1")
    assert issue is not None
    assert (issue.translation_placeholders or {})["raum"] == "Elternzimmer"
    assert "fehlt in der Favoritenliste" not in caplog.text


# ---------------------------------------------------------------- 4. Lautsprecher


async def test_lautsprecher_hinzu_wechsel_weg_ohne_neuladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Standard-Favorit kommt und geht; die Beobachtung folgt dem neuen Lautsprecher."""
    hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": FAVORITEN})
    hass.states.async_set(LAUTSPRECHER2, "idle", {"source_list": ["Radio Bob"]})
    entry = await einrichten(hass, freezer, person("p1", "Vater"), raum("r1", "Flur"))
    weg = ausfaelle(hass)

    daten_aendern(hass, entry, "r1", lautsprecher=LAUTSPRECHER)
    await hass.async_block_till_done()
    favorit = entity_id(hass, "select", "r1", "standard_favorit")
    assert hass.states.get(favorit).attributes["options"] == [  # type: ignore[union-attr]
        "kein_favorit",
        *FAVORITEN,
    ]

    daten_aendern(hass, entry, "r1", lautsprecher=LAUTSPRECHER2)
    await hass.async_block_till_done()
    # Neue Favoritenliste des neuen Lautsprechers erscheint ohne Lauf
    hass.states.async_set(LAUTSPRECHER2, "idle", {"source_list": ["Radio Bob", "FFH"]})
    await hass.async_block_till_done()
    assert hass.states.get(favorit).attributes["options"] == [  # type: ignore[union-attr]
        "kein_favorit",
        "Radio Bob",
        "FFH",
    ]

    daten_aendern(hass, entry, "r1", lautsprecher=None)
    await hass.async_block_till_done()
    assert (
        er.async_get(hass).async_get_entity_id("select", DOMAIN, "r1_standard_favorit")
        is None
    )
    assert hass.states.get(favorit) is None
    neuladen.assert_not_called()
    assert weg == []


async def test_alter_lautsprecher_wird_nicht_mehr_beobachtet(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Nach dem Wechsel stößt der alte Lautsprecher keine Aktualisierung mehr an."""
    hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": FAVORITEN})
    hass.states.async_set(LAUTSPRECHER2, "idle", {"source_list": ["Radio Bob"]})
    entry = await einrichten(
        hass, freezer, raum("r1", "Flur", lautsprecher=LAUTSPRECHER)
    )
    daten_aendern(hass, entry, "r1", lautsprecher=LAUTSPRECHER2)
    await hass.async_block_till_done()
    with patch.object(entry.runtime_data, "async_update_listeners") as melden:
        hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": ["anders"]})
        await hass.async_block_till_done()
        melden.assert_not_called()
        hass.states.async_set(LAUTSPRECHER2, "idle", {"source_list": ["anders"]})
        await hass.async_block_till_done()
        melden.assert_called()


async def test_umbenennen_und_neuer_lautsprecher_in_einem_schritt(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Die neue Auswahl bekommt ihre ID gleich aus dem neuen Namen."""
    hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": FAVORITEN})
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    sub = entry.subentries["r1"]
    hass.config_entries.async_update_subentry(
        entry,
        sub,
        title="Bad",
        data=MappingProxyType(dict(sub.data) | {"lautsprecher": LAUTSPRECHER}),
    )
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    assert entity_id(hass, "select", "r1", "standard_favorit").startswith("select.bad_")
    assert all(
        e.split(".")[1].startswith("bad_") for e in entities_von(hass, entry, "r1")
    )


# ---------------------------------------------------------------- 5. Aktorik


async def test_taste_kommt_und_geht_ohne_neuladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Erstes Licht → Taste; letztes Licht weg → Taste weg; der Rest bleibt."""
    hass.states.async_set(LICHT, "off")
    entry = await einrichten(hass, freezer, person("p1", "Vater"), raum("r1", "Flur"))
    weg = ausfaelle(hass)
    daten_aendern(hass, entry, "r1", lichter=[LICHT])
    await hass.async_block_till_done()
    pruefe_entities(
        hass,
        "r1",
        RAUM_ENTITIES | {"button": ("tag_beginnen", "tag_beenden", "wecken_beenden")},
    )
    taste = entity_id(hass, "button", "r1", "wecken_beenden")
    daten_aendern(hass, entry, "r1", lichter=[])
    await hass.async_block_till_done()
    assert hass.states.get(taste) is None
    assert (
        er.async_get(hass).async_get_entity_id("button", DOMAIN, "r1_wecken_beenden")
        is None
    )
    pruefe_entities(hass, "r1", RAUM_ENTITIES)
    neuladen.assert_not_called()
    assert weg == []


# ---------------------------------------------------------------- 6. Werte, Sonstiges


async def test_reine_wertaenderung_rechnet_nur_neu(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Zeitplan geändert: neu gerechnet, Registry unverändert."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"), raum("r1", "Flur"))
    alt = entities_von(hass, entry, "p1") + entities_von(hass, entry, "r1")
    weg = ausfaelle(hass)
    daten_aendern(
        hass,
        entry,
        "p1",
        zeitplan=PLAN | {"dienstag": {"beginn": "05:30:00", "ende": "22:00:00"}},
    )
    daten_aendern(hass, entry, "r1", zeitplan=RAUM_PLAN, klemm_beginn=30)
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    assert weg == []
    assert entities_von(hass, entry, "p1") + entities_von(hass, entry, "r1") == alt
    assert hass.states.get(
        entity_id(hass, "sensor", "p1", "naechster_wecker")
    ).state == (  # type: ignore[union-attr]
        "2026-07-14T03:30:00+00:00"
    )


async def test_aenderung_am_haupteintrag_ohne_neuladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Haus-Einstellungen geändert: nur neu rechnen."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    hass.config_entries.async_update_entry(entry, data={"sonne_morgen": "civil"})
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    pruefe_entities(hass, "p1", PERSON_ENTITIES)


async def test_zwei_schnelle_aenderungen(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
    neuladen: MagicMock,
) -> None:
    """Zwei Änderungen ohne Pause: kein doppeltes Anlegen oder Umbenennen."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    umbenennen(hass, entry, "p1", "Papa")
    neu(entry, hass, person("p2", "Mutter"))
    umbenennen(hass, entry, "p1", "Vati")
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    assert all(
        e.split(".")[1].startswith("vati_") for e in entities_von(hass, entry, "p1")
    )
    assert len(entities_von(hass, entry, "p2")) == 14
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR]


async def test_aenderung_nach_dem_entladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Nach dem Entladen bleibt eine Änderung ohne Folgen und ohne Fehler."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    assert await hass.config_entries.async_unload(entry.entry_id)
    neu(entry, hass, person("p2", "Mutter"))
    umbenennen(hass, entry, "p1", "Papa")
    await hass.async_block_till_done()
    assert entities_von(hass, entry, "p2") == []


async def test_raum_und_person_nacheinander_neu(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Ohne Untereinträge eingerichtet, dann Raum und Person: Person wählt den Raum."""
    entry = await einrichten(hass, freezer)
    neu(entry, hass, raum("r1", "Flur"))
    neu(entry, hass, person("p1", "Kind1"))
    await hass.async_block_till_done()
    neuladen.assert_not_called()
    await waehle_raum(hass, "p1", "Flur")
    assert hass.states.get(entity_id(hass, "sensor", "p1", "status")).state == (  # type: ignore[union-attr]
        "werktag"
    )


async def test_listener_nach_dem_entladen_tut_nichts(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Ein schon gestarteter Update-Listener läuft nach dem Entladen ins Leere."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    listener = entry.update_listeners[0]
    assert await hass.config_entries.async_unload(entry.entry_id)
    neu(entry, hass, person("p2", "Mutter"))
    await listener(hass, entry)
    await hass.async_block_till_done()
    assert entities_von(hass, entry, "p2") == []


async def test_fremde_entity_am_geraet_bleibt(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Eine Entity einer anderen Integration am HomeWake-Gerät wird nicht umbenannt."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    andere = MockConfigEntry(domain="template")
    andere.add_to_hass(hass)
    nummer = geraet(hass, "r1")
    assert nummer is not None
    fremd = er.async_get(hass).async_get_or_create(
        "sensor",
        "template",
        "extra",
        config_entry=andere,
        device_id=nummer.id,
        suggested_object_id="flur_extra",
    )
    umbenennen(hass, entry, "r1", "Diele")
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get(fremd.entity_id) is not None
    assert fremd.entity_id == "sensor.flur_extra"


async def test_fehler_beim_umbenennen_einer_id(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Lehnt die Registry eine neue ID ab, bleibt die alte (Log), der Rest folgt."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    ent_reg = er.async_get(hass)
    weckzeit = entity_id(hass, "sensor", "r1", "weckzeit")
    original = ent_reg.async_update_entity

    def update(entity_id: str, **kwargs: Any) -> er.RegistryEntry:
        if entity_id == weckzeit:
            msg = "schon vergeben"
            raise ValueError(msg)
        return original(entity_id, **kwargs)

    with patch.object(ent_reg, "async_update_entity", side_effect=update):
        umbenennen(hass, entry, "r1", "Diele")
        await hass.async_block_till_done()
    assert entity_id(hass, "sensor", "r1", "weckzeit") == weckzeit
    assert entity_id(hass, "sensor", "r1", "tagesende").startswith("sensor.diele_")
    assert "schon vergeben" in caplog.text


async def test_umbenennen_ohne_geraet(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Gibt es (noch) kein Gerät, ist nichts umzubenennen."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    _umbenennen(hass, entry, "unbekannt", "Alt", "Neu")
    assert geraet(hass, "unbekannt") is None


async def test_entladen_waehrend_des_neurechnens(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Wird während des Neurechnens entladen, legt keine Plattform mehr etwas an."""
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    coordinator = entry.runtime_data

    async def refresh() -> None:
        entry.mock_state(hass, ConfigEntryState.NOT_LOADED)

    with patch.object(coordinator, "async_refresh", side_effect=refresh):
        neu(entry, hass, person("p2", "Mutter"))
        await hass.async_block_till_done()
    assert entities_von(hass, entry, "p2") == []
    entry.mock_state(hass, ConfigEntryState.LOADED)  # fürs Aufräumen des Tests


async def test_aenderung_waehrend_des_einrichtens_laedt_neu(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, neuladen: MagicMock
) -> None:
    """Strukturänderung, während HomeWake noch einrichtet: einmal neu laden.

    HA führt das Neuladen erst nach dem Einrichten aus; so geht keine
    Änderung verloren.
    """
    entry = await einrichten(hass, freezer, person("p1", "Vater"))
    listener = entry.update_listeners[0]
    entry.mock_state(hass, ConfigEntryState.SETUP_IN_PROGRESS)
    neu(entry, hass, person("p2", "Mutter"))
    await listener(hass, entry)
    entry.mock_state(hass, ConfigEntryState.LOADED)  # fürs Aufräumen des Tests
    neuladen.assert_called_once_with(entry.entry_id)
