"""Exercise switches, fans and curtains through real Home Assistant services."""

from dataclasses import replace
from unittest.mock import AsyncMock

import pytest
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from pyplexilent import PlexilentError
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.plexilent.const import SCAN_INTERVAL

from . import setup_integration
from .conftest import DEVICES


@pytest.mark.parametrize(
    ("domain", "service", "entity", "data", "device", "sent"),
    [
        ("switch", "turn_on", "switch.switch_20", {}, "m:20", {"on": True}),
        ("switch", "turn_off", "switch.switch_20", {}, "m:20", {"on": False}),
        ("fan", "turn_on", "fan.fan", {}, "m:22", {"on": True}),
        ("fan", "turn_off", "fan.fan", {}, "m:22", {"on": False}),
        ("fan", "turn_on", "fan.fan", {"percentage": 25}, "m:22", {"speed": 1}),
        ("fan", "set_percentage", "fan.fan", {"percentage": 0}, "m:22", {"on": False}),
        ("fan", "set_percentage", "fan.fan", {"percentage": 50}, "m:22", {"speed": 2}),
        ("fan", "set_percentage", "fan.fan", {"percentage": 100}, "m:22", {"speed": 4}),
        ("cover", "open_cover", "cover.curtain", {}, "m:12", {"position": 100}),
        ("cover", "close_cover", "cover.curtain", {}, "m:12", {"position": 0}),
        ("cover", "stop_cover", "cover.curtain", {}, "m:12", {"stop": True}),
        (
            "cover",
            "set_cover_position",
            "cover.curtain",
            {"position": 70},
            "m:12",
            {"position": 70},
        ),
    ],
)
async def test_services(
    hass, client, entry, domain, service, entity, data, device, sent
):
    """Each supported platform sends its own API fields and reports failures."""
    await setup_integration(hass, entry)
    await hass.services.async_call(
        domain, service, {"entity_id": entity, **data}, blocking=True
    )
    client.command.assert_awaited_once_with(device, **sent)
    client.command.side_effect = PlexilentError("unreachable")
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            domain, service, {"entity_id": entity, **data}, blocking=True
        )


async def test_platform_states_and_missing_devices(hass, client, entry, freezer):
    """Uncertainty stays unknown, and missing devices retain IDs for recovery."""
    await setup_integration(hass, entry)
    assert hass.states.get("fan.fan").attributes["percentage"] == 50
    assert hass.states.get("cover.curtain").attributes["current_position"] == 40
    assert hass.states.get("cover.curtain").attributes["device_class"] == "curtain"
    registry = er.async_get(hass)
    before = {
        entity.entity_id: entity.unique_id for entity in registry.entities.values()
    }
    client.devices.return_value = [
        replace(d, on=None, speed=None, position=None) for d in DEVICES
    ]
    freezer.tick(SCAN_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.is_state("switch.switch_20", STATE_UNKNOWN)
    assert hass.states.is_state("fan.fan", STATE_UNKNOWN)
    assert hass.states.get("fan.fan").attributes.get("percentage") is None
    assert hass.states.is_state("cover.curtain", STATE_UNKNOWN)

    client.devices.return_value = []
    freezer.tick(SCAN_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert all(
        hass.states.is_state(entity_id, STATE_UNAVAILABLE) for entity_id in before
    )
    client.devices.return_value = list(DEVICES)
    freezer.tick(SCAN_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert before == {
        entity.entity_id: entity.unique_id for entity in registry.entities.values()
    }
    assert hass.states.is_state("fan.fan", "on")


async def test_reload_and_remove_do_not_unlink_account(hass, client, entry):
    """Reload keeps registry IDs; removing one HA cannot revoke other installations."""
    client.unlink = AsyncMock()
    await setup_integration(hass, entry)
    registry = er.async_get(hass)
    before = {entity.entity_id: entity.id for entity in registry.entities.values()}
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert before == {
        entity.entity_id: entity.id for entity in registry.entities.values()
    }
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    client.unlink.assert_not_awaited()
    assert not hass.states.async_entity_ids("light")
    assert not hass.states.async_entity_ids("switch")
    assert not hass.states.async_entity_ids("fan")
    assert not hass.states.async_entity_ids("cover")


async def test_fan_unknown_speed(hass, client, entry):
    """An on fan with no speed does not invent a percentage."""
    client.devices.return_value = [
        replace(d, speed=None) if d.type == "fan" else d for d in DEVICES
    ]
    await setup_integration(hass, entry)
    assert hass.states.is_state("fan.fan", "on")
    assert hass.states.get("fan.fan").attributes.get("percentage") is None
