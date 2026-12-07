"""Tests für „Tag beginnen“ und „Tag beenden“ pro Raum (ARCHITEKTUR.md 4.5, E107).

Ablauf in jedem Test wie in HomeWake: ein Lauf (``berechne_raum``), dann die
Taste mit dessen Ergebnis und demselben „jetzt“, dann der nächste Lauf mit dem
neuen Zustand.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime, timedelta

import pytest

from custom_components.homewake.logic.raum import (
    Ablehnung,
    RaumEingaben,
    RaumErgebnis,
    RaumQuelle,
    RaumWecken,
    RaumZustand,
    tag_beenden,
    tag_beginnen,
)
from custom_components.homewake.logic.speicher import (
    raum_zustand_aus_json,
    raum_zustand_zu_json,
)
from tests.logic.test_raum_tag import BERLIN, DIENSTAG, MITTWOCH, eingaben, lokal
from tests.logic.test_raum_zustand import SCHLAFZIMMER, VATER, angekuendigt, rechne

MONTAG = date(2026, 7, 13)
# Raum ohne Personen: Standardplan Mo-Fr 06:00-22:15
WOHNZIMMER = eingaben()


def druecke_beginnen(
    e: RaumEingaben, zustand: RaumZustand, uhrzeit: str, tag: date = DIENSTAG
) -> RaumZustand:
    """Lauf und „Tag beginnen“ zur selben Ortszeit; erwartet keine Ablehnung."""
    r = rechne(e, zustand, uhrzeit, tag)
    neu = tag_beginnen(r, jetzt=lokal(tag, uhrzeit))
    assert isinstance(neu, RaumZustand)
    return neu


def druecke_beenden(
    e: RaumEingaben, zustand: RaumZustand, uhrzeit: str, tag: date = DIENSTAG
) -> RaumZustand:
    """Lauf und „Tag beenden“ zur selben Ortszeit; erwartet keine Ablehnung."""
    r = rechne(e, zustand, uhrzeit, tag)
    neu = tag_beenden(r, jetzt=lokal(tag, uhrzeit))
    assert isinstance(neu, RaumZustand)
    return neu


def ablehnung_beginnen(
    e: RaumEingaben, zustand: RaumZustand, uhrzeit: str
) -> RaumZustand | Ablehnung:
    """Ergebnis von „Tag beginnen“ nach einem Lauf zur Ortszeit am DIENSTAG."""
    r = rechne(e, zustand, uhrzeit)
    return tag_beginnen(r, jetzt=lokal(DIENSTAG, uhrzeit))


def ablehnung_beenden(
    e: RaumEingaben, zustand: RaumZustand, uhrzeit: str
) -> RaumZustand | Ablehnung:
    """Ergebnis von „Tag beenden“ nach einem Lauf zur Ortszeit am DIENSTAG."""
    r = rechne(e, zustand, uhrzeit)
    return tag_beenden(r, jetzt=lokal(DIENSTAG, uhrzeit))


ANGEKUENDIGT = angekuendigt(
    "06:30",
    licht=True,
    radio=True,
    favorit="WDR 2",
    quelle=RaumQuelle.PERSONEN,
    weckende=("Vater",),
)


def geweckt_um_0630() -> RaumZustand:
    """Zustand nach dem planmäßigen Wecken um 06:30 (Tagesbeginn 06:58:58)."""
    return rechne(SCHLAFZIMMER, ANGEKUENDIGT, "06:30").zustand


# ---------------------------------------------------- Tag beginnen vor dem Wecken


def test_tag_beginnen_vor_dem_wecken_weckt_jetzt() -> None:
    """Noch nicht geweckt: Weckzeit = Tagesbeginn = jetzt, Wecken im nächsten Lauf."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    r = rechne(SCHLAFZIMMER, neu, "05:00")
    assert r.jetzt_geweckt
    assert r.geweckt_um == lokal(DIENSTAG, "05:00")
    assert r.weckzeit == lokal(DIENSTAG, "05:00")
    assert r.wach
    assert r.tag


def test_tag_beginnen_wird_nicht_an_dawn_geklemmt() -> None:
    """Dawn ist erst 06:58:58: Der Tagesbeginn bleibt trotzdem 05:00 (E107)."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    r = rechne(SCHLAFZIMMER, neu, "05:00:01")
    assert r.tagesbeginn == lokal(DIENSTAG, "05:00")
    assert r.tagesende == lokal(DIENSTAG, "20:30")


def test_tag_beginnen_weckt_mit_den_angekuendigten_werten() -> None:
    """Licht, Radio, Favorit wie angekündigt, Quelle manuell, Weckende leer."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    r = rechne(SCHLAFZIMMER, neu, "05:00")
    assert (r.licht, r.radio, r.favorit) == (True, True, "WDR 2")
    assert r.quelle is RaumQuelle.MANUELL
    assert r.weckende == ()
    # Die Personen im Raum werden weiter live angezeigt.
    assert r.personen == ("Mutter", "Vater")


def test_nach_tag_beginnen_wird_morgen_angekuendigt() -> None:
    """Nach dem manuellen Wecken gibt es heute kein zweites Wecken."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    erster = rechne(SCHLAFZIMMER, neu, "05:00")
    assert erster.zustand.angekuendigt is not None
    assert erster.zustand.angekuendigt.zeit == lokal(MITTWOCH, "06:15")
    zweiter = rechne(SCHLAFZIMMER, erster.zustand, "06:30")
    assert not zweiter.jetzt_geweckt
    assert zweiter.weckzeit == lokal(DIENSTAG, "05:00")
    assert zweiter.quelle is RaumQuelle.MANUELL
    assert zweiter.tagesbeginn == lokal(DIENSTAG, "05:00")


def test_tag_beginnen_weckt_genau_einmal() -> None:
    """Mehrere Läufe nach dem Druck melden nur einmal „gerade geweckt“."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    erster = rechne(SCHLAFZIMMER, neu, "05:00:01")
    zweiter = rechne(SCHLAFZIMMER, erster.zustand, "05:00:02")
    assert erster.jetzt_geweckt
    assert not zweiter.jetzt_geweckt


def test_tag_beginnen_im_raum_mit_standardplan() -> None:
    """Raum ohne Personen: manuell geweckt, ohne Licht/Radio."""
    zustand = rechne(WOHNZIMMER, RaumZustand(), "04:00").zustand
    neu = druecke_beginnen(WOHNZIMMER, zustand, "05:00")
    r = rechne(WOHNZIMMER, neu, "05:00")
    assert r.jetzt_geweckt
    assert r.quelle is RaumQuelle.MANUELL
    assert (r.licht, r.radio, r.favorit, r.weckende) == (False, False, None, ())


def test_tag_beginnen_kurz_nach_mitternacht() -> None:
    """00:30 erlaubt: Das planmäßige Wecken um 06:00 entfällt für den Raum."""
    zustand = rechne(WOHNZIMMER, RaumZustand(), "23:00", MONTAG).zustand
    neu = druecke_beginnen(WOHNZIMMER, zustand, "00:30")
    erster = rechne(WOHNZIMMER, neu, "00:30")
    assert erster.jetzt_geweckt
    um_sechs = rechne(WOHNZIMMER, erster.zustand, "06:00")
    assert not um_sechs.jetzt_geweckt
    assert um_sechs.weckzeit == lokal(DIENSTAG, "00:30")
    assert um_sechs.tag


def test_tag_beginnen_mit_zustand_von_gestern() -> None:
    """Eingefrorene Werte von gestern stören nicht (E21)."""
    gestern = RaumZustand(
        datum=MONTAG,
        geweckt=RaumWecken(zeit=lokal(MONTAG, "06:00")),
        tagesbeginn=lokal(MONTAG, "06:00"),
        tagesende=lokal(MONTAG, "22:15"),
        angekuendigt=RaumWecken(zeit=lokal(DIENSTAG, "06:00")),
    )
    neu = druecke_beginnen(WOHNZIMMER, gestern, "05:00")
    r = rechne(WOHNZIMMER, neu, "05:00")
    assert r.jetzt_geweckt
    assert r.tagesbeginn == lokal(DIENSTAG, "05:00")
    assert r.tagesende == lokal(DIENSTAG, "22:15")


# ----------------------------------------------- Tag beginnen nach dem Wecken


def test_tag_beginnen_nach_dem_wecken_setzt_nur_den_tagesbeginn() -> None:
    """Geweckt, aber noch nicht Tag (Dawn 06:58:58): nur Tagesbeginn = jetzt."""
    zustand = geweckt_um_0630()
    vorher = rechne(SCHLAFZIMMER, zustand, "06:40")
    assert vorher.wach
    assert not vorher.tag
    neu = druecke_beginnen(SCHLAFZIMMER, zustand, "06:40")
    r = rechne(SCHLAFZIMMER, neu, "06:40")
    assert not r.jetzt_geweckt
    assert r.tag
    assert r.tagesbeginn == lokal(DIENSTAG, "06:40")
    assert r.weckzeit == lokal(DIENSTAG, "06:30")
    assert r.quelle is RaumQuelle.PERSONEN
    assert r.weckende == ("Vater",)


def test_tag_beginnen_nach_stillem_wecken() -> None:
    """Raum still geweckt (E23, ohne Ankündigung): nur Tagesbeginn, kein Schalten."""
    neu = druecke_beginnen(SCHLAFZIMMER, RaumZustand(), "06:40")
    r = rechne(SCHLAFZIMMER, neu, "06:40")
    assert not r.jetzt_geweckt
    assert r.tag
    assert r.tagesbeginn == lokal(DIENSTAG, "06:40")


def test_tag_beginnen_genau_zur_faelligen_weckzeit() -> None:
    """Druck, wenn das planmäßige Wecken fällig, aber noch nicht verarbeitet ist.

    Das planmäßige Wecken bleibt (Quelle Personen, 06:30) und schaltet im
    nächsten Lauf; nur der Tagesbeginn wird jetzt (Nachtrag E107).
    """
    vorher = rechne(SCHLAFZIMMER, ANGEKUENDIGT, "06:30")
    assert vorher.jetzt_geweckt
    neu = tag_beginnen(vorher, jetzt=lokal(DIENSTAG, "06:30"))
    assert isinstance(neu, RaumZustand)
    r = rechne(SCHLAFZIMMER, neu, "06:30:01")
    assert r.jetzt_geweckt
    assert r.geweckt_um == lokal(DIENSTAG, "06:30")
    assert r.quelle is RaumQuelle.PERSONEN
    assert (r.licht, r.radio, r.favorit) == (True, True, "WDR 2")
    assert r.tagesbeginn == lokal(DIENSTAG, "06:30")
    assert r.tag


# ----------------------------------------------------- Tag beginnen: Ablehnung


def test_tag_beginnen_bei_tag_wird_abgelehnt() -> None:
    """Schon Tag: kein zweiter Tag."""
    assert (
        ablehnung_beginnen(SCHLAFZIMMER, geweckt_um_0630(), "08:00")
        is Ablehnung.SCHON_TAG
    )


def test_tag_beginnen_nach_tagesende_wird_abgelehnt() -> None:
    """Tagesende (20:30) erreicht: Ablehnung."""
    zustand = rechne(SCHLAFZIMMER, geweckt_um_0630(), "20:30").zustand
    assert ablehnung_beginnen(SCHLAFZIMMER, zustand, "21:00") is Ablehnung.TAG_VORBEI


def test_tag_beginnen_nach_manuellem_tagesende_wird_abgelehnt() -> None:
    """Nach „Tag beenden“ gibt es heute keinen zweiten Tag."""
    neu = druecke_beenden(SCHLAFZIMMER, geweckt_um_0630(), "12:00")
    assert ablehnung_beginnen(SCHLAFZIMMER, neu, "12:00:01") is Ablehnung.TAG_VORBEI


def test_tag_beginnen_zweimal_am_tag_wird_abgelehnt() -> None:
    """Einmal pro Tag: der zweite Druck trifft auf „schon Tag“."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    zustand = rechne(SCHLAFZIMMER, neu, "05:00").zustand
    assert ablehnung_beginnen(SCHLAFZIMMER, zustand, "05:10") is Ablehnung.SCHON_TAG


# --------------------------------------------------------------- Tag beenden


def test_tag_beenden_waehrend_tag() -> None:
    """Tagesende = jetzt; Tag und Wach aus, bis Mitternacht eingefroren."""
    neu = druecke_beenden(SCHLAFZIMMER, geweckt_um_0630(), "12:00")
    r = rechne(SCHLAFZIMMER, neu, "12:00")
    assert r.tagesende == lokal(DIENSTAG, "12:00")
    assert not r.tag
    assert not r.wach
    spaeter = rechne(SCHLAFZIMMER, r.zustand, "19:00")
    assert spaeter.tagesende == lokal(DIENSTAG, "12:00")
    assert not spaeter.tag
    assert spaeter.tagesbeginn == lokal(DIENSTAG, "06:58:58")


def test_tag_beenden_aendert_das_wecken_nicht() -> None:
    """Weckzeit, Quelle und Licht/Radio bleiben; kein neues Wecken."""
    neu = druecke_beenden(SCHLAFZIMMER, geweckt_um_0630(), "12:00")
    r = rechne(SCHLAFZIMMER, neu, "12:00")
    assert not r.jetzt_geweckt
    assert r.weckzeit == lokal(DIENSTAG, "06:30")
    assert r.quelle is RaumQuelle.PERSONEN
    assert (r.licht, r.radio) == (True, True)


@pytest.mark.parametrize("uhrzeit", ["05:00", "06:40", "21:00"])
def test_tag_beenden_ohne_tag_wird_abgelehnt(uhrzeit: str) -> None:
    """Vor dem Wecken, vor dem Tagesbeginn und nach dem Tagesende: Ablehnung."""
    zustand = ANGEKUENDIGT if uhrzeit == "05:00" else geweckt_um_0630()
    assert ablehnung_beenden(SCHLAFZIMMER, zustand, uhrzeit) is Ablehnung.KEIN_TAG


def test_tag_beenden_zweimal_wird_abgelehnt() -> None:
    """Nach „Tag beenden“ ist kein Tag mehr."""
    neu = druecke_beenden(SCHLAFZIMMER, geweckt_um_0630(), "12:00")
    assert ablehnung_beenden(SCHLAFZIMMER, neu, "12:01") is Ablehnung.KEIN_TAG


def test_tag_beenden_genau_zur_faelligen_weckzeit_weckt_trotzdem() -> None:
    """Fälliges Wecken (ohne Dawn: Tag ab Weckzeit) wird trotz Tagesende geschaltet."""
    e = eingaben(VATER)
    zustand = angekuendigt("06:30", licht=True, quelle=RaumQuelle.PERSONEN)
    vorher = rechne(e, zustand, "06:30")
    assert vorher.jetzt_geweckt
    assert vorher.tag
    neu = tag_beenden(vorher, jetzt=lokal(DIENSTAG, "06:30"))
    assert isinstance(neu, RaumZustand)
    r = rechne(e, neu, "06:30:01")
    assert r.jetzt_geweckt
    assert r.licht
    assert not r.tag
    assert r.tagesende == lokal(DIENSTAG, "06:30")


# ---------------------------------------------- Speicher, Mitternacht, Randfälle


def test_manuelle_werte_ueberstehen_einen_neustart() -> None:
    """Quelle „manuell“ und Tagesbeginn werden gespeichert und wieder gelesen."""
    neu = druecke_beginnen(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    zustand = rechne(SCHLAFZIMMER, neu, "05:00").zustand
    gelesen = raum_zustand_aus_json(raum_zustand_zu_json(zustand))
    assert gelesen == zustand
    r = rechne(SCHLAFZIMMER, gelesen, "07:00")
    assert not r.jetzt_geweckt
    assert r.quelle is RaumQuelle.MANUELL
    assert r.tagesbeginn == lokal(DIENSTAG, "05:00")


def test_mitternacht_verwirft_die_manuellen_werte() -> None:
    """Am nächsten Tag gilt wieder der Plan."""
    neu = druecke_beginnen(WOHNZIMMER, RaumZustand(), "05:00")
    heute = rechne(WOHNZIMMER, neu, "05:00")
    neu = druecke_beenden(WOHNZIMMER, heute.zustand, "18:00")
    r = rechne(WOHNZIMMER, neu, "00:00", MITTWOCH)
    assert r.weckzeit == lokal(MITTWOCH, "06:00")
    assert r.tagesbeginn == lokal(MITTWOCH, "06:00")
    assert r.tagesende == lokal(MITTWOCH, "22:15")
    assert r.quelle is RaumQuelle.STANDARDPLAN
    nach_dem_wecken = rechne(WOHNZIMMER, r.zustand, "06:00", MITTWOCH)
    assert nach_dem_wecken.jetzt_geweckt


def test_zeitumstellung_tag_beginnen_nach_der_umstellung() -> None:
    """29.03.2026: 03:30 Sommerzeit ist echt eine Stunde nach 01:30 Winterzeit."""
    sonntag = date(2026, 3, 29)
    neu = druecke_beginnen(WOHNZIMMER, RaumZustand(), "03:30", sonntag)
    r = rechne(WOHNZIMMER, neu, "03:30", sonntag)
    assert r.jetzt_geweckt
    assert r.tag
    assert r.tagesbeginn.utcoffset() == timedelta(hours=2)
    vorher = datetime(2026, 3, 29, 1, 30, tzinfo=BERLIN)
    assert r.tagesbeginn.timestamp() - vorher.timestamp() == 3600


def test_ohne_dawn_und_dusk() -> None:
    """Polarnacht (keine Dämmerung): die Tasten wirken genauso."""
    e = replace(eingaben(VATER), sonne_heute=SCHLAFZIMMER.sonne_morgen)
    neu = druecke_beginnen(e, RaumZustand(), "05:00")
    r = rechne(e, neu, "05:00")
    assert r.jetzt_geweckt
    assert r.tagesbeginn == lokal(DIENSTAG, "05:00")
    neu = druecke_beenden(e, r.zustand, "05:30")
    assert not rechne(e, neu, "05:30").tag


@pytest.mark.parametrize("taste", [tag_beginnen, tag_beenden])
def test_jetzt_ohne_zeitzone_ist_ein_fehler(taste: object) -> None:
    """„jetzt“ muss zeitzonenbehaftet sein (Architektur-Regel 2)."""
    r: RaumErgebnis = rechne(SCHLAFZIMMER, ANGEKUENDIGT, "05:00")
    with pytest.raises(ValueError, match="zeitzonenbehaftet"):
        taste(r, jetzt=datetime(2026, 7, 14, 5, 0))  # type: ignore[operator]  # noqa: DTZ001


def test_ablehnung_ist_der_uebersetzungsschluessel() -> None:
    """Die Werte der Ablehnung sind die Schlüssel der Fehlermeldungen."""
    assert {a.value for a in Ablehnung} == {
        "tag_beginnen_schon_tag",
        "tag_beginnen_tag_vorbei",
        "tag_beenden_kein_tag",
    }
