"""Darstellung der Entities in HA: Name, Kategorie, Symbole (E104, E105)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.icon import async_get_icons

from custom_components.homewake.const import DOMAIN
from custom_components.homewake.logic.person import PersonStatus
from tests.test_person_sensoren import einrichten, entity_id, person
from tests.test_raum_sensoren import raum

ORDNER = Path(__file__).parent.parent / "custom_components" / "homewake"
LAUTSPRECHER = "media_player.test_lautsprecher"
LICHT = "light.test_licht"
# Einstellungen, die auf der Geräteseite unter „Konfiguration“ stehen (E105 (1))
KONFIGURATION = {("p1", "raum"), ("p1", "favorit"), ("r1", "standard_favorit")}


def lade(datei: str) -> Any:
    """JSON-Datei der Integration als Dict."""
    return json.loads((ORDNER / datei).read_text(encoding="utf-8"))


async def vater_im_schlafzimmer(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Person Vater und Raum Schlafzimmer mit Licht und Lautsprecher."""
    hass.states.async_set(LAUTSPRECHER, "idle", {"source_list": ["hr3"]})
    await einrichten(
        hass,
        freezer,
        person("p1", "Vater"),
        raum("r1", "Schlafzimmer", lichter=[LICHT], lautsprecher=LAUTSPRECHER),
    )


# ---------------------------------------------------------------- Name (E104)


async def test_status_sensor_heisst_status_naechster_wecker(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Neuer Name; der translation_key bleibt ``status`` (Karte sucht danach)."""
    await einrichten(hass, freezer, person("p1", "Vater"))
    eid = entity_id(hass, "sensor", "p1", "status")
    assert eid == "sensor.vater_next_alarm_status"
    state = hass.states.get(eid)
    assert state is not None
    assert state.attributes["friendly_name"] == "Vater Next alarm status"
    eintrag = er.async_get(hass).async_get(eid)
    assert eintrag is not None
    assert eintrag.translation_key == "status"


async def test_bestehender_status_sensor_behaelt_seine_entity_id(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Stand der Sensor schon in der Registry, bleibt die alte ID (kein Breaking)."""
    er.async_get(hass).async_get_or_create(
        "sensor", DOMAIN, "p1_status", suggested_object_id="vater_status"
    )
    await einrichten(hass, freezer, person("p1", "Vater"))
    assert entity_id(hass, "sensor", "p1", "status") == "sensor.vater_status"
    state = hass.states.get("sensor.vater_status")
    assert state is not None
    assert state.attributes["friendly_name"] == "Vater Next alarm status"


@pytest.mark.parametrize(
    ("datei", "name"),
    [
        ("strings.json", "Next alarm status"),
        ("translations/en.json", "Next alarm status"),
        ("translations/de.json", "Status nächster Wecker"),
    ],
)
def test_name_des_status_sensors_in_allen_sprachen(datei: str, name: str) -> None:
    """Der Name steht in jeder Übersetzungsdatei."""
    assert lade(datei)["entity"]["sensor"]["status"]["name"] == name


# ---------------------------------------------------------------- Kategorie (E105 (1))


async def test_nur_die_auswahlen_sind_konfiguration(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Raum, Radio-Favorit und Standard-Favorit: Konfiguration; alle anderen ohne."""
    await vater_im_schlafzimmer(hass, freezer)
    eintraege = er.async_entries_for_config_entry(
        er.async_get(hass), hass.config_entries.async_entries(DOMAIN)[0].entry_id
    )
    gefunden = set()
    for eintrag in eintraege:
        schluessel = (eintrag.config_subentry_id, eintrag.translation_key)
        if schluessel in KONFIGURATION:
            assert eintrag.entity_category is EntityCategory.CONFIG, schluessel
            gefunden.add(schluessel)
        else:
            assert eintrag.entity_category is None, schluessel
    assert gefunden == KONFIGURATION
    # Taste und Standard-Favorit sind dabei, also wurden alle Plattformen geprüft
    assert ("r1", "wecken_beenden") in {
        (e.config_subentry_id, e.translation_key) for e in eintraege
    }


# ---------------------------------------------------------------- Symbole (E105 (3))


def test_jede_entity_hat_ein_symbol() -> None:
    """icons.json kennt genau die Entities aus strings.json, alle mit mdi-Symbol."""
    entities = lade("strings.json")["entity"]
    symbole = lade("icons.json")["entity"]
    assert {
        (plattform, schluessel)
        for plattform, liste in entities.items()
        for schluessel in liste
    } == {
        (plattform, schluessel)
        for plattform, liste in symbole.items()
        for schluessel in liste
    }
    for liste in symbole.values():
        for eintrag in liste.values():
            assert set(eintrag) <= {"default", "state"}
            assert eintrag["default"].startswith("mdi:")
            for symbol in eintrag.get("state", {}).values():
                assert symbol.startswith("mdi:")


def test_status_hat_ein_symbol_je_wert() -> None:
    """Jeder Status-Wert hat ein eigenes Symbol, kein unbekannter Wert."""
    status = lade("icons.json")["entity"]["sensor"]["status"]["state"]
    assert set(status) == {s.value for s in PersonStatus}


@pytest.mark.parametrize(
    ("plattform", "schluessel"),
    [
        ("binary_sensor", "tag"),
        ("binary_sensor", "wach"),
        ("switch", "ausnahme"),
        ("switch", "licht_zeitplan"),
        ("switch", "radio_zeitplan"),
    ],
)
def test_an_und_aus_haben_verschiedene_symbole(plattform: str, schluessel: str) -> None:
    """Zweiwertige Entities zeigen den Zustand im Symbol."""
    eintrag = lade("icons.json")["entity"][plattform][schluessel]
    assert set(eintrag["state"]) == {"on", "off"}
    assert eintrag["state"]["on"] != eintrag["state"]["off"]


async def test_ha_laedt_die_symbole(hass: HomeAssistant) -> None:
    """HA findet icons.json der Integration (Pfad und Format stimmen)."""
    symbole = await async_get_icons(hass, "entity", integrations=[DOMAIN])
    assert symbole[DOMAIN]["binary_sensor"]["tag"]["state"]["on"] == "mdi:weather-sunny"
