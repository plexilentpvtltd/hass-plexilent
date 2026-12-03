"""Tests for the Plexilent config flow."""

from unittest.mock import MagicMock

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pyplexilent import PlexilentAuthError, PlexilentConnectionError
from pytest_homeassistant.common import MockConfigEntry

from custom_components.plexilent.const import DOMAIN

USER_INPUT = {CONF_EMAIL: " Me@X.com ", CONF_PASSWORD: "pw"}


async def test_user(hass: HomeAssistant, client: MagicMock) -> None:
    """Signing in creates an entry holding the refresh token, never the password."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "me@x.com"
    assert result["data"] == {CONF_EMAIL: "me@x.com", "refresh_token": "r1"}
    assert result["result"].unique_id == "me@x.com"
    client.login.assert_awaited_with("me@x.com", "pw")


@pytest.mark.parametrize(
    ("error", "key"),
    [
        (PlexilentAuthError, "invalid_auth"),
        (PlexilentConnectionError, "cannot_connect"),
        (RuntimeError, "unknown"),
    ],
)
async def test_user_errors_recover(
    hass: HomeAssistant, client: MagicMock, error: type[Exception], key: str
) -> None:
    """A failed sign-in shows the error and the form can be submitted again."""
    client.login.side_effect = error
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": key}

    client.login.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_already_configured(
    hass: HomeAssistant, client: MagicMock, entry: MockConfigEntry
) -> None:
    """The same account cannot be added twice."""
    entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reauth(hass, client, entry):
    """Rejected credentials recover without changing account or entity identities."""
    entry.add_to_hass(hass)
    entry.async_start_reauth(hass)
    await hass.async_block_till_done()
    [flow] = hass.config_entries.flow.async_progress()
    assert flow["step_id"] == "reauth_confirm"
    client.login.side_effect = PlexilentAuthError
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"password": "bad"}
    )
    assert result["errors"] == {"base": "invalid_auth"}
    client.login.side_effect = None
    client.login.return_value = "replacement-token"
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"password": "pw"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.unique_id == "me@x.com"
    assert entry.data == {"email": "me@x.com", "refresh_token": "replacement-token"}
