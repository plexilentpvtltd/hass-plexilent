"""Config flow and controls through the published client and a bounded HTTP cloud."""

from dataclasses import asdict

import pyplexilent
import pytest
from aiohttp import web
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

from custom_components.plexilent.const import DOMAIN

from .conftest import DEVICES


@pytest.mark.enable_socket
async def test_login_control_refresh_and_recovery(hass, aiohttp_server, monkeypatch):
    """Use actual HTTP and pyplexilent, not mocked integration clients."""
    devices = {}
    for device in DEVICES:
        data = asdict(device)
        data["cctMin"] = data.pop("cct_min")
        data["cctMax"] = data.pop("cct_max")
        devices[device.id] = data
    state = {"access": "initial", "expire": False, "down": False, "revoked": False}
    calls = []

    async def token(request):
        form = await request.post()
        assert form["client_id"] == "plexilent-homeassistant"
        calls.append(("token", form["grant_type"]))
        if form["grant_type"] == "password":
            assert form["username"] == "me@example.test"
            if form["password"] != "fake-password":
                return web.json_response({"error": "invalid_grant"}, status=400)
            return web.json_response(
                {"access_token": state["access"], "refresh_token": "fake-refresh"}
            )
        assert form["refresh_token"] == "fake-refresh"
        if state["revoked"]:
            return web.json_response({"error": "invalid_grant"}, status=400)
        state["access"] = "renewed"
        return web.json_response({"access_token": state["access"]})

    async def api(request):
        assert request.headers["Authorization"] == "Bearer " + state["access"]
        if state["down"]:
            return web.json_response({"error": "unavailable"}, status=503)
        if state["expire"]:
            state["expire"] = False
            return web.json_response({"error": "token_expired"}, status=401)
        if request.method == "GET":
            return web.json_response({"devices": list(devices.values())})
        device_id = request.match_info["device_id"]
        body = await request.json()
        calls.append(("command", device_id, body))
        device = devices[device_id]
        device.update({k: v for k, v in body.items() if k != "stop"})
        if "speed" in body:
            device["on"] = True
        return web.json_response({"device": device})

    app = web.Application()
    app.router.add_post("/voiceToken", token)
    app.router.add_get("/voiceHomeAssistant/devices", api)
    app.router.add_post("/voiceHomeAssistant/devices/{device_id}", api)
    server = await aiohttp_server(app, access_log=None)
    monkeypatch.setattr(pyplexilent, "BASE_URL", str(server.make_url("")).rstrip("/"))
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"email": " Me@example.test ", "password": "bad"}
    )
    assert result["errors"] == {"base": "invalid_auth"}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"email": " Me@example.test ", "password": "fake-password"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    entry = result["result"]
    assert entry.data == {"email": "me@example.test", "refresh_token": "fake-refresh"}
    assert hass.states.is_state("light.gate", "on")

    kitchen_id = er.async_get(hass).async_get_entity_id("light", DOMAIN, "m:2")
    assert kitchen_id is not None
    state["expire"] = True
    for domain, service, entity, data in [
        (
            "light",
            "turn_on",
            kitchen_id,
            {"brightness": 255, "color_temp_kelvin": 3000},
        ),
        ("switch", "turn_off", "switch.switch_20", {}),
        ("fan", "set_percentage", "fan.fan", {"percentage": 75}),
        ("cover", "set_cover_position", "cover.curtain", {"position": 70}),
        ("cover", "stop_cover", "cover.curtain", {}),
    ]:
        await hass.services.async_call(
            domain, service, {"entity_id": entity, **data}, blocking=True
        )
    assert ("command", "m:2", {"on": True, "brightness": 100, "cct": 3000}) in calls
    assert ("command", "m:20", {"on": False}) in calls
    assert ("command", "m:22", {"speed": 3}) in calls
    assert ("command", "m:12", {"position": 70}) in calls
    assert ("command", "m:12", {"stop": True}) in calls
    assert calls.count(("token", "refresh_token")) == 2
    assert hass.states.is_state("switch.switch_20", "off")
    assert hass.states.get("fan.fan").attributes["percentage"] == 75
    assert hass.states.get("cover.curtain").attributes["current_position"] == 70

    state["down"] = True
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.is_state("light.gate", "unavailable")
    state["down"] = False
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.is_state("light.gate", "on")

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("cover.curtain").attributes["current_position"] == 70
    state["expire"] = True
    state["revoked"] = True
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.is_state("light.gate", "unavailable")
    assert [flow["step_id"] for flow in hass.config_entries.flow.async_progress()] == [
        "reauth_confirm"
    ]
