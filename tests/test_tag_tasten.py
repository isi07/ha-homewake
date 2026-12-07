"""Tests für die Tasten „Tag beginnen“ und „Tag beenden“ pro Raum (E107).

Vater weckt im Schlafzimmer (Licht und Lautsprecher) planmäßig um 06:15; im
Winter ist es dann noch dunkel. Die Fachregeln selbst prüft
``tests/logic/test_raum_manuell.py``; hier geht es um Entities, Schalten,
Speichern und Fehlermeldungen.
"""

from __future__ import annotations

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er

from custom_components.homewake.const import DOMAIN
from tests.test_dynamische_geraete import neu
from tests.test_hinweise import daten_aendern
from tests.test_person_sensoren import einrichten, entity_id, vorspulen, zustand
from tests.test_raum_sensoren import raum
from tests.test_schalten import LICHT, WINTER, aufbau, mitschreiben, tag

TASTEN = ("tag_beginnen", "tag_beenden")


async def druecken(hass: HomeAssistant, schluessel: str, sid: str = "r1") -> None:
    """Taste eines Raums drücken, wie es eine Automation tut."""
    await hass.services.async_call(
        "button",
        "press",
        {"entity_id": entity_id(hass, "button", sid, schluessel)},
        blocking=True,
    )
    await hass.async_block_till_done()


def weckzeit_attribute(hass: HomeAssistant, sid: str = "r1") -> dict[str, Any]:
    """Attribute des Weckzeit-Sensors eines Raums."""
    state = hass.states.get(entity_id(hass, "sensor", sid, "weckzeit"))
    assert state is not None
    return dict(state.attributes)


def eingeschaltet(aufrufe: list[tuple[str, str, dict[str, Any]]]) -> list[str]:
    """Nur die Einschalt-Aktionen (Licht an, Play)."""
    return [f"{d}.{s}" for d, s, _ in aufrufe if s in {"turn_on", "media_play"}]


# ---------------------------------------------------------------- Anlegen


async def test_tasten_bei_jedem_raum_auch_ohne_geraete(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Auch ein Raum ohne Licht und Lautsprecher bekommt beide Tasten."""
    await einrichten(hass, freezer, raum("r1", "Flur"))
    ent_reg = er.async_get(hass)
    for schluessel in TASTEN:
        eintrag = ent_reg.async_get(entity_id(hass, "button", "r1", schluessel))
        assert eintrag is not None
        assert eintrag.translation_key == schluessel
        assert eintrag.config_subentry_id == "r1"
        assert eintrag.entity_category is None


async def test_neuer_raum_bekommt_tasten_ohne_neuladen(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Dynamische Geräte (E97): Tasten kommen mit dem neuen Raum."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    neu(entry, hass, raum("r2", "Wohnzimmer"))
    await hass.async_block_till_done()
    for schluessel in TASTEN:
        state = hass.states.get(entity_id(hass, "button", "r2", schluessel))
        assert state is not None
        assert state.state != STATE_UNAVAILABLE


async def test_tasten_nicht_verfuegbar_bei_kaputtem_plan(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Ein Raum ohne Rechenergebnis (E46) hat keine bedienbaren Tasten."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    daten_aendern(hass, entry, "r1", zeitplan={})
    await hass.async_block_till_done()
    for schluessel in TASTEN:
        state = hass.states.get(entity_id(hass, "button", "r1", schluessel))
        assert state is not None
        assert state.state == STATE_UNAVAILABLE


async def test_raum_ohne_ergebnis_wird_abgelehnt(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Direkt am Coordinator (die Taste ist dann nicht verfügbar): Ablehnung."""
    entry = await einrichten(hass, freezer, raum("r1", "Flur"))
    daten_aendern(hass, entry, "r1", zeitplan={})
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError) as fehler:
        await entry.runtime_data.async_tag_beginnen("r1")
    assert fehler.value.translation_key == "raum_nicht_berechnet"
    assert fehler.value.translation_placeholders == {"raum": "Flur"}


# ------------------------------------------------------------ Tag beginnen


async def test_tag_beginnen_vor_dem_wecken_weckt_sofort(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """05:00: Raum sofort wach und Tag, Licht und Radio schalten einmal."""
    aufrufe = mitschreiben(hass)
    await aufbau(hass, freezer)
    freezer.move_to(tag(WINTER, "05:00:00"))
    await druecken(hass, "tag_beginnen")
    assert eingeschaltet(aufrufe) == ["light.turn_on", "media_player.media_play"]
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_ON
    assert zustand(hass, "binary_sensor", "r1", "wach") == STATE_ON
    assert zustand(hass, "sensor", "r1", "weckzeit") == "2026-11-24T04:00:00+00:00"
    assert zustand(hass, "sensor", "r1", "tagesbeginn") == "2026-11-24T04:00:00+00:00"
    attribute = weckzeit_attribute(hass)
    assert attribute["quelle"] == "manuell"
    assert attribute["weckende"] == []
    # Personen bleiben unberührt (E107).
    assert zustand(hass, "binary_sensor", "p1", "wach") == STATE_OFF


async def test_nach_tag_beginnen_kein_zweites_wecken(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Um 06:15 weckt der Raum nicht noch einmal; die Person wird wach."""
    aufrufe = mitschreiben(hass)
    await aufbau(hass, freezer)
    freezer.move_to(tag(WINTER, "05:00:00"))
    await druecken(hass, "tag_beginnen")
    aufrufe.clear()
    await vorspulen(hass, freezer, tag(WINTER, "06:15:00"))
    assert eingeschaltet(aufrufe) == []
    assert zustand(hass, "binary_sensor", "p1", "wach") == STATE_ON


async def test_tag_beginnen_wird_sofort_gespeichert_und_uebersteht_neustart(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Ohne Warten gespeichert; nach dem Neuladen kein zweites Schalten."""
    aufrufe = mitschreiben(hass)
    entry = await aufbau(hass, freezer)
    freezer.move_to(tag(WINTER, "05:00:00"))
    await druecken(hass, "tag_beginnen")
    gespeichert = hass_storage[f"{DOMAIN}.{entry.entry_id}"]["data"]["raeume"]["r1"]
    assert gespeichert["zustand"]["geweckt"]["quelle"] == "manuell"
    aufrufe.clear()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert eingeschaltet(aufrufe) == []
    assert weckzeit_attribute(hass)["quelle"] == "manuell"
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_ON


async def test_tag_beginnen_nur_tagesbeginn_wird_sofort_gespeichert(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Geweckt um 06:15, noch dunkel: nur Tagesbeginn = jetzt, sofort gespeichert."""
    aufrufe = mitschreiben(hass)
    entry = await aufbau(hass, freezer)
    await vorspulen(hass, freezer, tag(WINTER, "06:15:00"))
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_OFF
    aufrufe.clear()
    freezer.move_to(tag(WINTER, "06:20:00"))
    await druecken(hass, "tag_beginnen")
    assert eingeschaltet(aufrufe) == []
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_ON
    assert zustand(hass, "sensor", "r1", "tagesbeginn") == "2026-11-24T05:20:00+00:00"
    gespeichert = hass_storage[f"{DOMAIN}.{entry.entry_id}"]["data"]["raeume"]["r1"]
    assert gespeichert["zustand"]["tagesbeginn"] == "2026-11-24T06:20:00+01:00"


async def test_druck_genau_zur_faelligen_weckzeit_schaltet_einmal(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Druck um 06:15, bevor der Timer-Lauf kam: planmäßig geweckt, genau einmal."""
    aufrufe = mitschreiben(hass)
    await aufbau(hass, freezer)
    freezer.move_to(tag(WINTER, "06:15:00"))
    await druecken(hass, "tag_beginnen")
    assert eingeschaltet(aufrufe) == ["light.turn_on", "media_player.media_play"]
    assert weckzeit_attribute(hass)["quelle"] == "personen"
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_ON
    aufrufe.clear()
    await vorspulen(hass, freezer, tag(WINTER, "06:15:00"))
    await vorspulen(hass, freezer, tag(WINTER, "06:16:00"))
    assert eingeschaltet(aufrufe) == []


async def test_tag_beginnen_bei_tag_wird_abgelehnt(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Schon Tag: übersetzte Ablehnung mit dem Raumnamen."""
    await aufbau(hass, freezer)
    await vorspulen(hass, freezer, tag(WINTER, "12:00:00"))
    with pytest.raises(ServiceValidationError) as fehler:
        await druecken(hass, "tag_beginnen")
    assert fehler.value.translation_domain == DOMAIN
    assert fehler.value.translation_key == "tag_beginnen_schon_tag"
    assert fehler.value.translation_placeholders == {"raum": "Schlafzimmer"}


async def test_tag_beginnen_nach_tagesende_wird_abgelehnt(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Tagesende erreicht: Ablehnung."""
    await aufbau(hass, freezer)
    await vorspulen(hass, freezer, tag(WINTER, "12:00:00"))
    await vorspulen(hass, freezer, tag(WINTER, "23:00:00"))
    with pytest.raises(ServiceValidationError) as fehler:
        await druecken(hass, "tag_beginnen")
    assert fehler.value.translation_key == "tag_beginnen_tag_vorbei"


# ------------------------------------------------------------- Tag beenden


async def test_tag_beenden_waehrend_tag(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Tag und Wach aus, sofort gespeichert; Licht/Radio bleiben, wie sie sind."""
    aufrufe = mitschreiben(hass)
    entry = await aufbau(hass, freezer)
    await vorspulen(hass, freezer, tag(WINTER, "06:15:00"))
    await vorspulen(hass, freezer, tag(WINTER, "12:00:00"))
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_ON
    aufrufe.clear()
    freezer.move_to(tag(WINTER, "12:30:00"))
    await druecken(hass, "tag_beenden")
    assert zustand(hass, "binary_sensor", "r1", "tag") == STATE_OFF
    assert zustand(hass, "binary_sensor", "r1", "wach") == STATE_OFF
    assert zustand(hass, "sensor", "r1", "tagesende") == "2026-11-24T11:30:00+00:00"
    assert aufrufe == []
    gespeichert = hass_storage[f"{DOMAIN}.{entry.entry_id}"]["data"]["raeume"]["r1"]
    assert gespeichert["zustand"]["tagesende"] == "2026-11-24T12:30:00+01:00"
    # Die Person bleibt wach (E107).
    assert zustand(hass, "binary_sensor", "p1", "wach") == STATE_ON


async def test_tag_beenden_schaltet_laufendes_wecken_nicht_aus(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Während des Weckens: kein Ausschalten, das macht „Wecken beenden“."""
    aufrufe = mitschreiben(hass)
    await aufbau(hass, freezer, elevation=90.0)
    freezer.move_to(tag(WINTER, "05:00:00"))
    await druecken(hass, "tag_beginnen")
    assert hass.states.get(LICHT).state == STATE_ON  # type: ignore[union-attr]
    aufrufe.clear()
    freezer.move_to(tag(WINTER, "05:10:00"))
    await druecken(hass, "tag_beenden")
    assert aufrufe == []
    assert hass.states.get(LICHT).state == STATE_ON  # type: ignore[union-attr]


async def test_tag_beenden_ohne_tag_wird_abgelehnt(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Vor dem Wecken: übersetzte Ablehnung."""
    await aufbau(hass, freezer)
    freezer.move_to(tag(WINTER, "05:00:00"))
    with pytest.raises(ServiceValidationError) as fehler:
        await druecken(hass, "tag_beenden")
    assert fehler.value.translation_key == "tag_beenden_kein_tag"
    assert fehler.value.translation_placeholders == {"raum": "Schlafzimmer"}
