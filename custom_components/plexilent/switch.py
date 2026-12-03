"""Wall panel gangs."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PlexilentConfigEntry
from .entity import PlexilentEntity, add_entities

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlexilentConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    add_entities(entry, async_add_entities, {"switch"}, PlexilentSwitch)


class PlexilentSwitch(PlexilentEntity, SwitchEntity):
    @property
    def is_on(self) -> bool | None:
        return self.device.on

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._send(on=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send(on=False)
