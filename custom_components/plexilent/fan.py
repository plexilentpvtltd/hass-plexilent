"""Touch panel fans (speeds 1..n)."""

from __future__ import annotations

import math
from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util.percentage import (
    percentage_to_ranged_value,
    ranged_value_to_percentage,
)

from .coordinator import PlexilentConfigEntry
from .entity import PlexilentEntity, add_entities

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlexilentConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    add_entities(entry, async_add_entities, {"fan"}, PlexilentFan)


class PlexilentFan(PlexilentEntity, FanEntity):
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    @property
    def _range(self) -> tuple[int, int]:
        return (1, self.device.speeds or 4)

    @property
    def speed_count(self) -> int:
        return self._range[1]

    @property
    def is_on(self) -> bool | None:
        return self.device.on

    @property
    def percentage(self) -> int | None:
        if self.device.on is None:
            return None
        if not self.device.on:
            return 0
        if self.device.speed is None:
            return None
        return ranged_value_to_percentage(self._range, self.device.speed)

    async def async_set_percentage(self, percentage: int) -> None:
        if percentage == 0:
            await self._send(on=False)
            return
        await self._send(
            speed=math.ceil(percentage_to_ranged_value(self._range, percentage))
        )

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        if percentage is not None:
            await self.async_set_percentage(percentage)
        else:
            await self._send(on=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send(on=False)
