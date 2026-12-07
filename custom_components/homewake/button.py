"""Tasten pro Raum (ARCHITEKTUR.md 3.7).

„Wecken beenden“ (E53, E60) nur bei Raum mit Lichtern oder Lautsprecher,
„Tag beginnen“ und „Tag beenden“ (E107) bei jedem Raum.
"""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import SUBENTRY_RAUM
from .coordinator import HomeWakeConfigEntry, HomeWakeCoordinator
from .entity import HomeWakeRaumEntity, entities_abgleichen

PARALLEL_UPDATES = 0

SCHLUESSEL = "wecken_beenden"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeWakeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Tasten der Räume an und gleicht sie bei Änderungen ab (E97)."""
    entities_abgleichen(hass, entry, async_add_entities, Platform.BUTTON, _entities)


def _entities(
    coordinator: HomeWakeCoordinator, subentry: ConfigSubentry
) -> list[HomeWakeRaumEntity]:
    """„Tag beginnen“/„Tag beenden“ immer, „Wecken beenden“ nur mit Aktorik."""
    if subentry.subentry_type != SUBENTRY_RAUM:
        return []
    tasten: list[HomeWakeRaumEntity] = [
        TagBeginnenTaste(coordinator, subentry, "tag_beginnen"),
        TagBeendenTaste(coordinator, subentry, "tag_beenden"),
    ]
    if coordinator.hat_aktorik(subentry.subentry_id):
        tasten.append(WeckenBeendenTaste(coordinator, subentry, SCHLUESSEL))
    return tasten


class WeckenBeendenTaste(HomeWakeRaumEntity, ButtonEntity):
    """Schaltet Licht und Radio des Raums sofort aus (E60).

    Nur, was noch so ist, wie HomeWake es gesetzt hat (E50); laufende
    Versuche und der Aus-Auftrag entfallen. Ohne laufendes Wecken passiert
    nichts. Auch in Automationen über ``button.press`` nutzbar.
    """

    @property
    def available(self) -> bool:
        """Immer verfügbar: Ausschalten soll auch ohne Rechenergebnis gehen."""
        return True

    async def async_press(self) -> None:
        """Wecken des Raums beenden."""
        self.coordinator.wecken_beenden(self._sid)


class TagBeginnenTaste(HomeWakeRaumEntity, ButtonEntity):
    """Zieht den Tagesbeginn des Raums einmal pro Tag auf jetzt vor (E107).

    Noch nicht geweckt → sofort wecken (Licht/Radio wie angekündigt). Ist
    schon Tag oder der Tag vorbei, kommt eine übersetzte Ablehnung.
    """

    async def async_press(self) -> None:
        """Tag im Raum beginnen."""
        await self.coordinator.async_tag_beginnen(self._sid)


class TagBeendenTaste(HomeWakeRaumEntity, ButtonEntity):
    """Zieht das Tagesende des Raums auf jetzt vor, nur während Tag (E107).

    Ein laufendes Wecken schaltet sie nicht aus („Wecken beenden“).
    """

    async def async_press(self) -> None:
        """Tag im Raum beenden."""
        await self.coordinator.async_tag_beenden(self._sid)
