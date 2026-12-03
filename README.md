# Plexilent for Home Assistant

Control Plexilent lights, wall-panel switches, supported fans and curtains from Home Assistant dashboards, scenes and automations.

This is maintained by Plexilent and distributed as a custom integration. It uses the Plexilent cloud; internet access and a working Plexilent Wi-Fi gateway are required. Bluetooth-only devices are not controlled directly by Home Assistant. Phone gateway operation is not yet verified for this release.

## Requirements

- Home Assistant **2026.12.0 or newer** (the currently tested minimum).
- A Plexilent account with an email and password. If you only use a social sign-in, set a password using the Plexilent account recovery flow first.
- Supported devices already paired in the Plexilent app and reachable through the gateway. Check that remote control works in the app first.

## Install

[Open Plexilent in Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=plexilentpvtltd&repository=hass-plexilent&category=integration)

Until catalog approval, this link offers to add the repository as a custom repository. You can also add `https://github.com/plexilentpvtltd/hass-plexilent` manually in Marketplace as an **Integration**. Install a released version. During candidate testing, select `0.2.0b1`; you may need to enable beta versions for this repository. A stable release is pending the physical checks in `docs/ACCEPTANCE.md`.

Then go to **Settings → Devices & services → Add integration → Plexilent** and enter your Plexilent email and password. The password is used for sign-in and is not retained in the configuration; the saved refresh token permits future connections. Protect your Home Assistant configuration and backups because they contain that token.

[Set up Plexilent after installation](https://my.home-assistant.io/redirect/config_flow_start/?domain=plexilent)

A first installation with a config flow can load immediately on recent Home Assistant versions. Restart Home Assistant whenever Marketplace requests it, including after an update.

## Supported controls

| Device reported by Plexilent | Home Assistant controls |
| --- | --- |
| Color + white light (`5ch`) | Power, brightness, hue/saturation, white temperature |
| Tunable-white light (`ct`) | Power, brightness, white temperature |
| Dimmable light (`dim`) | Power and brightness |
| On/off light (`onoff`) | Power |
| Wall-panel gang (`switch`) | Power, one entity per gang |
| Fan (`fan`) | Power and supported speed steps, shown as a percentage |
| Curtain (`curtain`) | Open, close, stop and position, when configured in Plexilent |

Sensors, device pairing, firmware updates, effects, and Plexilent-specific configuration screens are not exposed. Rooms suggest Home Assistant areas; rooms and groups are not additional devices. Multiple homes use distinct device identities even when names match. Review entity names when setting up automations.

For example, use Home Assistant's automation editor to turn a Plexilent light on at sunset, or turn a fan off at a chosen time. Commands depend on the gateway and internet connection being available.

## State and availability

The integration polls the account every **30 seconds**. Changes made elsewhere can take a polling interval plus network delay to appear. Command responses update Home Assistant immediately, but are not proof that the physical device moved or lit up. Offline gateways/devices or a failed fetch make affected entities unavailable; normal polling recovers after connectivity returns. Unsupported devices are ignored.

## Authentication and removal

Expired access tokens are refreshed automatically. If the saved refresh token is rejected, Home Assistant requests reauthentication. Use the repair/setup prompt to enter the password again; existing entity identities are retained.

Remove Plexilent from **Settings → Devices & services** to delete this installation's configuration. Removal does not sign out the Plexilent app or revoke other Home Assistant installations. Remove the repository from Marketplace separately if you no longer need its files; follow any restart prompt.

## Troubleshooting

- **Cannot connect:** check Home Assistant's internet connection and Plexilent service availability, then retry.
- **Invalid authentication:** use the Plexilent app account's email/password, rather than Home Assistant credentials.
- **Devices unavailable:** check the same device through remote control in the Plexilent app and verify gateway connectivity.
- **No devices:** confirm the account has supported devices and a configured gateway.
- **Unexpected controls:** report the device type and integration/Home Assistant versions. Never attach passwords, tokens or unredacted configuration backups.

[Report an issue](https://github.com/plexilentpvtltd/hass-plexilent/issues). Include the integration version, Home Assistant version, device type, action and approximate time. Redact private data from logs.

## Development

Use Python 3.14.2 or newer. Tests use Home Assistant's official helpers pinned to the supported release:

```sh
uv venv --python 3.14
uv pip install -r requirements-test.txt
.venv/bin/python scripts/test.py --cov=custom_components.plexilent --cov-report=term-missing
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

CI also runs hassfest and HACS validation. Passing automated checks is separate from physical-device acceptance; release evidence is recorded in `docs/ACCEPTANCE.md`.
