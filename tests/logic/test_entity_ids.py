"""Tests für das Umbenennen von Entity-IDs mit dem Gerätenamen (E97)."""

from __future__ import annotations

import pytest

from custom_components.homewake.logic.entity_ids import umbenannte_entity_id


@pytest.mark.parametrize(
    ("entity_id", "erwartet"),
    [
        ("sensor.flur_weckzeit", "sensor.og_flur_weckzeit"),
        ("binary_sensor.flur_tag", "binary_sensor.og_flur_tag"),
        # Nachsatz für doppelte IDs bleibt erhalten
        ("binary_sensor.flur_tag_2", "binary_sensor.og_flur_tag_2"),
        # Selbst geändert oder mit Bereich davor: bleibt
        ("sensor.mein_wecker", None),
        ("sensor.og_flur_weckzeit", None),
        # Nur der Anfang zählt, nicht ein Teil mitten in der ID
        ("sensor.alter_flur_weckzeit", None),
    ],
)
def test_umbenennen_nur_mit_altem_anfang(entity_id: str, erwartet: str | None) -> None:
    """Nur IDs, die mit ``<domain>.<alter Slug>_`` beginnen, bekommen den neuen."""
    assert umbenannte_entity_id(entity_id, "flur", "og_flur") == erwartet


def test_praefix_braucht_den_unterstrich() -> None:
    """„kind“ ist nicht der Anfang von „kind1_…“."""
    assert umbenannte_entity_id("sensor.kind1_status", "kind", "kind2") is None


@pytest.mark.parametrize(("alt", "neu"), [("", "flur"), ("flur", ""), ("flur", "flur")])
def test_leerer_oder_gleicher_slug(alt: str, neu: str) -> None:
    """Ohne verwertbaren alten/neuen Namen oder ohne Änderung: nichts umbenennen."""
    assert umbenannte_entity_id("sensor.flur_weckzeit", alt, neu) is None


def test_id_ohne_domain() -> None:
    """Eine ID ohne Punkt wird nicht angefasst."""
    assert umbenannte_entity_id("flur_weckzeit", "flur", "og_flur") is None
