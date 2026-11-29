"""Uhrzeit-Entities von HomeWake: Ausnahme-Weckzeit (Bedienung, 3.6)."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import SUBENTRY_PERSON
from .coordinator import HomeWakeConfigEntry, HomeWakeCoordinator
from .entity import HomeWakePersonEntity, entities_abgleichen

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeWakeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt pro Person die Ausnahme-Weckzeit an."""
    entities_abgleichen(hass, entry, async_add_entities, Platform.TIME, _entities)


def _entities(
    coordinator: HomeWakeCoordinator, subentry: ConfigSubentry
) -> list[AusnahmeZeit]:
    """Ausnahme-Weckzeit einer Person (Räume haben keine)."""
    if subentry.subentry_type != SUBENTRY_PERSON:
        return []
    return [AusnahmeZeit(coordinator, subentry, "ausnahme_zeit")]


class AusnahmeZeit(HomeWakePersonEntity, TimeEntity):
    """Uhrzeit der Ausnahme; bei aktiver Ausnahme wird sie geprüft (E18).

    Ohne eigene Uhrzeit zeigt sie den Beginn der Standard-Zeile (E63).
    """

    @property
    def native_value(self) -> time | None:
        """Eigene Uhrzeit oder der Standard-Beginn."""
        return self.coordinator.ausnahme_zeit(self._sid)

    async def async_set_value(self, value: time) -> None:
        """Uhrzeit setzen (geprüft, wenn die Ausnahme an ist)."""
        await self.coordinator.async_setze_bedienung(self._sid, ausnahme_zeit=value)
