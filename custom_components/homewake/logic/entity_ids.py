"""Entity-IDs beim Umbenennen einer Person oder eines Raums (E97).

HA erzeugt die Entity-ID beim ersten Anlegen aus Gerätename und Entity-Name,
z. B. ``sensor.schlafzimmer_weckzeit``. Wird der Untereintrag umbenannt, soll
die ID dem neuen Namen folgen, aber nur, solange sie noch mit dem automatisch
erzeugten Teil aus dem alten Namen beginnt. Die Slugs (Namen in ID-Form)
liefert die HA-Schicht, weil ``slugify`` aus Home Assistant kommt.
"""

from __future__ import annotations


def umbenannte_entity_id(entity_id: str, alt_slug: str, neu_slug: str) -> str | None:
    """Neue Entity-ID oder None, wenn die ID bleiben soll.

    Aus ``<domain>.<alt_slug>_<rest>`` wird ``<domain>.<neu_slug>_<rest>``.
    Beginnt die ID anders (selbst geändert, Bereich davor), ist ein Slug leer
    oder ändert er sich nicht, bleibt sie.
    """
    domain, punkt, objekt = entity_id.partition(".")
    if not punkt or not alt_slug or not neu_slug or alt_slug == neu_slug:
        return None
    anfang = f"{alt_slug}_"
    if not objekt.startswith(anfang):
        return None
    return f"{domain}.{neu_slug}_{objekt.removeprefix(anfang)}"
