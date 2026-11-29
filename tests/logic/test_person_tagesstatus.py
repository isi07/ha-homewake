"""Tests für Tagesstatus heute/morgen und die vorbelegte Ausnahme-Zeit (E63, E70).

Die Karte zeigt für heute und morgen je einen Status mit Grund. Bisher gab es
nur den Status für den Tag des nächsten Weckers.
"""

from __future__ import annotations

from datetime import time

from custom_components.homewake.logic.person import (
    GRUND_KEIN_RAUM,
    KandidatTag,
    LichtRadio,
    PersonStatus,
    PersonZustand,
    Profil,
    TagInfo,
)
from tests.logic.test_person_wecken import (
    DIENSTAG,
    GEWECKT,
    LEER,
    MITTWOCH,
    eingaben,
    lokal,
    rechne,
)


def test_normaler_tag_hat_wochentag_als_grund() -> None:
    """Dienstag und Mittwoch: Werktag mit dem Wochentag als Grund."""
    r = rechne(eingaben(), LEER, DIENSTAG, "04:00")
    assert (r.status_heute, r.grund_heute) == (PersonStatus.WERKTAG, "dienstag")
    assert (r.status_morgen, r.grund_morgen) == (PersonStatus.WERKTAG, "mittwoch")


def test_feiertag_morgen() -> None:
    """Morgen Feiertag: Status Feiertag mit Namen, heute unverändert."""
    r = rechne(eingaben(morgen=TagInfo(feiertag="Testtag")), LEER, DIENSTAG, "04:00")
    assert (r.status_heute, r.grund_heute) == (PersonStatus.WERKTAG, "dienstag")
    assert (r.status_morgen, r.grund_morgen) == (PersonStatus.FEIERTAG, "Testtag")


def test_urlaub_heute_schulferien_morgen() -> None:
    """Urlaub ohne Grund (9 #2), Schulferien mit Namen."""
    r = rechne(
        eingaben(heute=TagInfo(urlaub=True), morgen=TagInfo(schulferien="Sommer")),
        LEER,
        DIENSTAG,
        "04:00",
    )
    assert (r.status_heute, r.grund_heute) == (PersonStatus.URLAUB, None)
    assert (r.status_morgen, r.grund_morgen) == (PersonStatus.SCHULFERIEN, "Sommer")


def test_ausnahme_heute_zeigt_heute_ausnahme() -> None:
    """Ausnahme heute 05:00 steht an: heute Ausnahme, morgen Werktag."""
    r = rechne(
        eingaben(ausnahme_aktiv=True, ausnahme_zeit=time(5, 0)), LEER, DIENSTAG, "04:00"
    )
    assert (r.status_heute, r.grund_heute) == (PersonStatus.AUSNAHME, None)
    assert (r.status_morgen, r.grund_morgen) == (PersonStatus.WERKTAG, "mittwoch")


def test_ausnahme_morgen_zeigt_morgen_ausnahme() -> None:
    """Heute schon geweckt: die Ausnahme gilt morgen (E17)."""
    r = rechne(
        eingaben(ausnahme_aktiv=True, ausnahme_zeit=time(5, 0)),
        GEWECKT,
        DIENSTAG,
        "07:00",
    )
    assert (r.status_heute, r.grund_heute) == (PersonStatus.WERKTAG, "dienstag")
    assert (r.status_morgen, r.grund_morgen) == (PersonStatus.AUSNAHME, None)


def test_ohne_raum_beide_tage_inaktiv() -> None:
    """Ohne Raum: heute und morgen Inaktiv mit Grund „kein Raum“ (E8)."""
    r = rechne(eingaben(raum_zugeordnet=False), LEER, DIENSTAG, "04:00")
    assert (r.status_heute, r.grund_heute) == (PersonStatus.INAKTIV, GRUND_KEIN_RAUM)
    assert (r.status_morgen, r.grund_morgen) == (PersonStatus.INAKTIV, GRUND_KEIN_RAUM)


# ---------------------------------------------------------------- E63


def test_ausnahme_ohne_eigene_zeit_nimmt_den_standard_beginn() -> None:
    """Ohne eigene Uhrzeit gilt der Beginn der Standard-Zeile (08:00, E63)."""
    r = rechne(eingaben(ausnahme_aktiv=True), LEER, DIENSTAG, "04:00")
    assert r.status is PersonStatus.AUSNAHME
    assert r.naechster_wecker == lokal(DIENSTAG, "08:00")
    assert not r.ausnahme_ignoriert


def test_ausnahme_ohne_eigene_zeit_gilt_morgen_wenn_heute_vorbei() -> None:
    """Nach 08:00 gilt die Standard-Zeit für morgen (E17)."""
    r = rechne(eingaben(ausnahme_aktiv=True), GEWECKT, DIENSTAG, "09:00")
    assert r.kandidat_tag is KandidatTag.MORGEN
    assert r.naechster_wecker == lokal(MITTWOCH, "08:00")


def test_nach_dem_wecken_durch_die_ausnahme_zeigt_heute_den_plan() -> None:
    """Die Ausnahme hat geweckt: heute wieder Werktag (Zustand merkt nichts, E70)."""
    zustand = PersonZustand(
        naechster_wecker=lokal(DIENSTAG, "05:00"), naechster_ist_ausnahme=True
    )
    r = rechne(
        eingaben(ausnahme_aktiv=True, ausnahme_zeit=time(5, 0)),
        zustand,
        DIENSTAG,
        "05:00",
    )
    assert r.jetzt_geweckt
    assert r.ausnahme_loeschen
    assert (r.status_heute, r.grund_heute) == (PersonStatus.WERKTAG, "dienstag")


# ------------------------------------------------------------ Licht/Radio pro Tag (E96)

WUENSCHE = {
    Profil.ZEITPLAN: LichtRadio(licht=True),
    Profil.STANDARD: LichtRadio(radio=True),
    Profil.AUSNAHME: LichtRadio(licht=True, radio=True),
}


def test_licht_radio_heute_und_morgen_aus_dem_profil_des_tags() -> None:
    """Heute Werktag (Zeitplan-Licht), morgen Feiertag (Standard-Radio)."""
    r = rechne(
        eingaben(licht_radio=WUENSCHE, morgen=TagInfo(feiertag="Testtag")),
        LEER,
        DIENSTAG,
        "04:00",
    )
    assert r.licht_radio_heute == LichtRadio(licht=True)
    assert r.licht_radio_morgen == LichtRadio(radio=True)


def test_licht_radio_nach_dem_wecken_bleiben_pro_tag() -> None:
    """Nach dem Wecken zeigt heute weiter den Wunsch von heute."""
    r = rechne(
        eingaben(licht_radio=WUENSCHE, morgen=TagInfo(urlaub=True)),
        GEWECKT,
        DIENSTAG,
        "07:00",
    )
    assert r.licht_radio_heute == LichtRadio(licht=True)
    assert r.licht_radio_morgen == LichtRadio(radio=True)
    # Der nächste Wecker ist morgen: dessen Wunsch wie bisher in licht_radio
    assert r.licht_radio == r.licht_radio_morgen


def test_licht_radio_der_ausnahme_am_tag_der_ausnahme() -> None:
    """Ausnahme morgen 05:00 (heute schon geweckt): morgen Ausnahme-Licht/Radio."""
    r = rechne(
        eingaben(licht_radio=WUENSCHE, ausnahme_aktiv=True, ausnahme_zeit=time(5, 0)),
        GEWECKT,
        DIENSTAG,
        "07:00",
    )
    assert r.licht_radio_heute == LichtRadio(licht=True)
    assert r.licht_radio_morgen == LichtRadio(licht=True, radio=True)


def test_licht_radio_auch_ohne_raum() -> None:
    """Inaktiv: Wunsch der Person trotzdem pro Tag (für die Karte)."""
    r = rechne(
        eingaben(licht_radio=WUENSCHE, raum_zugeordnet=False), LEER, DIENSTAG, "04:00"
    )
    assert r.licht_radio_heute == LichtRadio(licht=True)
