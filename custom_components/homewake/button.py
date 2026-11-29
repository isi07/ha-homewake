"""Taste „Wecken beenden“ pro Raum (ARCHITEKTUR.md 3.7, E53, E60)."""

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
    """Legt die Taste für jeden Raum mit Lichtern oder Lautsprecher an (E97)."""
    entities_abgleichen(hass, entry, async_add_entities, Platform.BUTTON, _entities)


def _entities(
    coordinator: HomeWakeCoordinator, subentry: ConfigSubentry
) -> list[WeckenBeendenTaste]:
    """Die Taste, solange der Raum Lichter oder einen Lautsprecher hat."""
    if subentry.subentry_type == SUBENTRY_RAUM and coordinator.hat_aktorik(
        subentry.subentry_id
    ):
        return [WeckenBeendenTaste(coordinator, subentry, SCHLUESSEL)]
    return []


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
