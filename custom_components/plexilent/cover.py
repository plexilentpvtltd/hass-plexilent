"""Curtain motors."""

from __future__ import annotations

from typing import Any

from homeassistant.components.cover import (
    ATTR_POSITION,
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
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
    add_entities(entry, async_add_entities, {"curtain"}, PlexilentCover)


class PlexilentCover(PlexilentEntity, CoverEntity):
    _attr_device_class = CoverDeviceClass.CURTAIN
    _attr_supported_features = (
        CoverEntityFeature.OPEN
        | CoverEntityFeature.CLOSE
        | CoverEntityFeature.STOP
        | CoverEntityFeature.SET_POSITION
    )

    @property
    def current_cover_position(self) -> int | None:
        return self.device.position

    @property
    def is_closed(self) -> bool | None:
        p = self.device.position
        return None if p is None else p == 0

    @property
    def is_opening(self) -> bool:
        return self.device.moving == "opening"

    @property
    def is_closing(self) -> bool:
        return self.device.moving == "closing"

    async def async_open_cover(self, **kwargs: Any) -> None:
        await self._send(position=100)

    async def async_close_cover(self, **kwargs: Any) -> None:
        await self._send(position=0)

    async def async_stop_cover(self, **kwargs: Any) -> None:
        await self._send(stop=True)

    async def async_set_cover_position(self, **kwargs: Any) -> None:
        await self._send(position=kwargs[ATTR_POSITION])
