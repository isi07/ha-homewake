"""Tests für den schnellen Start: Feiertage aus dem Speicher (E102, E106)."""

from __future__ import annotations

import asyncio
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant.common import MockConfigEntry

from custom_components.homewake import feiertage
from custom_components.homewake.const import DOMAIN
from custom_components.homewake.coordinator import (
    ISSUE_FEIERTAGE,
    HomeWakeCoordinator,
)
from tests.test_person_sensoren import entity_id, person, zustand
from tests.test_raum_sensoren import raum, waehle_raum

EINTRAG = "eintrag1"
SPEICHER = f"{DOMAIN}.{EINTRAG}"


def speicher_mit_feiertagen(hass_storage: dict[str, Any], daten: Any) -> None:
    """Speicherdatei von HomeWake, wie sie ein früherer Lauf hinterlassen hat."""
    hass_storage[SPEICHER] = {
        "version": 1,
        "minor_version": 1,
        "key": SPEICHER,
        "data": {"personen": {}, "raeume": {}, "feiertage": daten},
    }


@contextmanager
def bibliothek_wartet() -> Iterator[tuple[asyncio.Event, list[tuple[Any, ...]]]]:
    """Die Bibliothek antwortet erst nach der Freigabe.

    Gibt die Freigabe und die Liste der Aufrufe (Land, Region, Jahr, Sprache)
    zurück.
    """
    freigabe = asyncio.Event()
    aufrufe: list[tuple[Any, ...]] = []
    original = HomeWakeCoordinator._feiertage_berechnen

    async def langsam(self: HomeWakeCoordinator, *args: Any) -> dict[date, str]:
        aufrufe.append(args)
        await freigabe.wait()
        return await original(self, *args)

    with patch.object(HomeWakeCoordinator, "_feiertage_berechnen", langsam):
        yield freigabe, aufrufe


async def einrichten(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, jetzt: str
) -> MockConfigEntry:
    """Vater im Schlafzimmer, Hessen; wartet nicht auf Hintergrund-Aufgaben."""
    hass.config.language = "de"
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to(jetzt)
    entry = MockConfigEntry(
        domain=DOMAIN,
        entry_id=EINTRAG,
        title="HomeWake",
        data={"land": "DE", "bundesland": "HE"},
        subentries_data=[person("p1", "Vater"), raum("r1", "Schlafzimmer")],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    await waehle_raum(hass, "p1", "Schlafzimmer")
    return entry


async def test_start_rechnet_mit_gespeicherten_feiertagen(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Erste Rechnung mit gespeichertem Feiertag, danach gilt die Bibliothek (E102).

    Die erste Rechnung wartet nicht auf die Bibliothek. Der gespeicherte
    „Feiertag“ am 30.04. ist veraltet: Die Hintergrund-Aufgabe ersetzt ihn,
    speichert und stößt einen Lauf an.
    """
    speicher_mit_feiertagen(
        hass_storage,
        {"ort": ["DE", "HE", "de"], "tage": {"2026-04-30": "Alter Feiertag"}},
    )
    with bibliothek_wartet() as (freigabe, aufrufe):
        await einrichten(hass, freezer, "2026-04-30 04:00:00+02:00")
        assert zustand(hass, "sensor", "p1", "status") == "feiertag"
        assert aufrufe  # die Bibliothek wurde gefragt, die Antwort steht noch aus
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
    assert zustand(hass, "sensor", "p1", "status") == "werktag"
    tage = hass_storage[SPEICHER]["data"]["feiertage"]["tage"]
    assert "2026-04-30" not in tage
    assert tage["2026-05-01"] == "Erster Mai"


async def test_erster_start_wartet_nicht_auf_die_bibliothek(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Ohne gespeicherte Feiertage: erst ohne Feiertag, nach dem Abruf mit (E102).

    Gespeichert werden nur die Feiertage von heute bis in 31 Tagen (E106):
    Himmelfahrt (14.05.) und Pfingstmontag (25.05.) ja, Fronleichnam (04.06.)
    nicht mehr.
    """
    with bibliothek_wartet() as (freigabe, _aufrufe):
        await einrichten(hass, freezer, "2026-05-01 04:00:00+02:00")
        assert zustand(hass, "sensor", "p1", "status") == "werktag"
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
    assert zustand(hass, "sensor", "p1", "status") == "feiertag"
    daten = hass_storage[SPEICHER]["data"]["feiertage"]
    assert daten["ort"] == ["DE", "HE", "de"]
    assert set(daten["tage"]) == {"2026-05-01", "2026-05-14", "2026-05-25"}


async def test_feiertage_eines_anderen_orts_zaehlen_nicht(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Gespeichert für Niedersachsen, eingerichtet für Hessen: erst kein Feiertag."""
    speicher_mit_feiertagen(
        hass_storage,
        {"ort": ["DE", "NI", "de"], "tage": {"2026-05-01": "Erster Mai"}},
    )
    with bibliothek_wartet() as (freigabe, _aufrufe):
        await einrichten(hass, freezer, "2026-05-01 04:00:00+02:00")
        assert zustand(hass, "sensor", "p1", "status") == "werktag"
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
    assert zustand(hass, "sensor", "p1", "status") == "feiertag"


@pytest.mark.parametrize(
    "daten",
    ["kaputt", {"ort": ["DE", "HE", "de"], "tage": {"2026-05-01": 1}}],
    ids=["kein_objekt", "kaputter_name"],
)
async def test_kaputter_speicher_der_feiertage(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
    daten: Any,
) -> None:
    """Unlesbare gespeicherte Feiertage werden ignoriert, ohne Absturz."""
    speicher_mit_feiertagen(hass_storage, daten)
    with bibliothek_wartet() as (freigabe, _aufrufe):
        await einrichten(hass, freezer, "2026-05-01 04:00:00+02:00")
        assert zustand(hass, "sensor", "p1", "status") == "werktag"
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
    assert zustand(hass, "sensor", "p1", "status") == "feiertag"


async def test_fehler_der_bibliothek_gespeicherte_feiertage_gelten_weiter(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Scheitert das Neuladen: Hinweis wie E37, gespeicherte Feiertage gelten."""
    speicher_mit_feiertagen(
        hass_storage,
        {"ort": ["DE", "HE", "de"], "tage": {"2026-05-01": "Erster Mai"}},
    )
    with patch.object(feiertage, "feiertage", side_effect=NotImplementedError("XX")):
        await einrichten(hass, freezer, "2026-05-01 04:00:00+02:00")
        await hass.async_block_till_done(wait_background_tasks=True)
    assert zustand(hass, "sensor", "p1", "status") == "feiertag"
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_FEIERTAGE) is not None
    # Auch der nächste Speicherstand behält sie.
    assert await hass.config_entries.async_unload(EINTRAG)
    tage = hass_storage[SPEICHER]["data"]["feiertage"]["tage"]
    assert tage == {"2026-05-01": "Erster Mai"}


async def test_entladen_waehrend_des_abrufs(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Entladen, während die Bibliothek rechnet: Ergebnis wird nicht gespeichert."""
    speicher_mit_feiertagen(
        hass_storage,
        {"ort": ["DE", "HE", "de"], "tage": {"2026-04-30": "Alter Feiertag"}},
    )
    with bibliothek_wartet() as (freigabe, _aufrufe):
        await einrichten(hass, freezer, "2026-04-30 04:00:00+02:00")
        assert await hass.config_entries.async_unload(EINTRAG)
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
    tage = hass_storage[SPEICHER]["data"]["feiertage"]["tage"]
    assert tage == {"2026-04-30": "Alter Feiertag"}


def test_holidays_wird_beim_laden_nicht_importiert() -> None:
    """Die Bibliothek wird erst bei Bedarf importiert, nicht beim Laden (E102)."""
    module = ", ".join(
        f"custom_components.homewake.{name}"
        for name in (
            "config_flow",
            "diagnostics",
            "binary_sensor",
            "button",
            "select",
            "sensor",
            "switch",
            "time",
        )
    )
    befehl = f"import sys, {module}; print('holidays' in sys.modules)"
    ergebnis = subprocess.run(
        [sys.executable, "-c", befehl],
        cwd=Path(__file__).parent.parent,
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    assert ergebnis.stdout.strip() == "False"


async def test_unveraenderte_feiertage_kein_neuer_lauf(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Sagt die Bibliothek dasselbe wie der Speicher: kein weiterer Lauf (E106)."""
    jahr = await hass.async_add_executor_job(
        feiertage.feiertage, "DE", "HE", 2026, "de"
    )
    heute = date(2026, 5, 1)
    vorrat = {
        tag.isoformat(): name
        for tag, name in jahr.items()
        if heute <= tag <= heute + timedelta(days=31)
    }
    speicher_mit_feiertagen(hass_storage, {"ort": ["DE", "HE", "de"], "tage": vorrat})
    original = HomeWakeCoordinator._async_update_data
    with (
        bibliothek_wartet() as (freigabe, _aufrufe),
        patch.object(
            HomeWakeCoordinator,
            "_async_update_data",
            autospec=True,
            side_effect=original,
        ) as lauf,
    ):
        await einrichten(hass, freezer, "2026-05-01 04:00:00+02:00")
        assert zustand(hass, "sensor", "p1", "status") == "feiertag"
        laeufe = lauf.call_count
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
        assert lauf.call_count == laeufe
    assert zustand(hass, "sensor", "p1", "status") == "feiertag"


async def test_ort_geaendert_waehrend_des_abrufs(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Ort geändert, während die Start-Aufgabe läuft: danach neu rechnen.

    Der neue Ort wird nachgeladen, auch wenn der alte in den nächsten 31 Tagen
    keinen Feiertag hat (14.07.: in Hessen keiner, in Frankreich ja).
    """
    with bibliothek_wartet() as (freigabe, _aufrufe):
        entry = await einrichten(hass, freezer, "2026-07-14 04:00:00+02:00")
        hass.config_entries.async_update_entry(entry, data={"land": "FR"})
        await hass.async_block_till_done()
        assert zustand(hass, "sensor", "p1", "status") == "werktag"
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
    assert zustand(hass, "sensor", "p1", "status") == "feiertag"


@pytest.mark.parametrize(
    ("jetzt", "drin"),
    [("2026-05-04 04:00:00+02:00", True), ("2026-05-03 04:00:00+02:00", False)],
    ids=["genau_31_tage", "32_tage"],
)
async def test_vorrat_endet_nach_31_tagen(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
    jetzt: str,
    drin: bool,
) -> None:
    """Fronleichnam (04.06.) ist vom 04.05. aus gespeichert, vom 03.05. nicht."""
    await einrichten(hass, freezer, jetzt)
    await hass.async_block_till_done(wait_background_tasks=True)
    tage = hass_storage[SPEICHER]["data"]["feiertage"]["tage"]
    assert ("2026-06-04" in tage) is drin


async def test_neujahr_morgen_aus_dem_speicher(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    """Am 31.12. kommt Neujahr „morgen“ aus dem Speicher, über die Jahresgrenze."""
    speicher_mit_feiertagen(
        hass_storage, {"ort": ["DE", "HE", "de"], "tage": {"2027-01-01": "Neujahr"}}
    )
    with bibliothek_wartet() as (freigabe, _aufrufe):
        await einrichten(hass, freezer, "2026-12-31 04:00:00+01:00")
        state = hass.states.get(entity_id(hass, "sensor", "p1", "status"))
        assert state is not None
        assert state.attributes["status_morgen"] == "feiertag"
        freigabe.set()
        await hass.async_block_till_done(wait_background_tasks=True)
