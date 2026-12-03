# Marketplace acceptance — 2026-12-03

Candidate: **0.2.0b1**, Home Assistant **2026.12.0**, Python **3.14.7**.

## Automated checks

- 37 tests passed on macOS arm64; 99.66% statement coverage (292/293 statements). Ruff checks and format passed.
- Latest Core head `877cbf7fcc2667cf82e68f272476574f09fcbc2c` verified against the closed PR's API metadata.
- Tests cover config-flow login and errors, duplicate accounts, saved token only, reauthentication, light controls, all switch/fan/curtain actions, unknown/offline/missing states, recovery, poll/command serialization, scheduled polling, reload and removal without account-wide unlink.
- HTTP contract test uses the published `pyplexilent==0.1.1` client against a local test cloud, including all four platforms, expired-token retry, outages, reload and revoked-token reauthentication. This is not a live physical test.
- Official `pytest-homeassistant==2026.12.0` helpers are used. The older third-party custom-component harness was incompatible and is not a dependency of this package.

## Live cloud checks

- Existing saved refresh token successfully resumed against the production Plexilent API on December 3.
- The owner-selected test home listed lights, switches, a fan and a curtain, but the cloud reported every device offline. No command was sent and no physical control success is claimed.

## Remaining release gates

- Passing hosted hassfest, HACS and test workflows.
- Install the published candidate through Marketplace into a clean Home Assistant configuration, using the declared dependency from PyPI.
- Owner completes fresh sign-in; verify restart retains the account and entity IDs.
- With the owner's test home online, observe actual light power/brightness/white/color, switch power, fan power/speed and curtain open/close/stop/position. Cloud command acknowledgements alone do not satisfy this gate.
- Confirm state changes from the app/physical controls reach Home Assistant; check offline/reconnect without resetting devices.
- Verify a candidate update preserves entity IDs and automations, and removal does not sign out another installation.
- Publish stable only after unresolved gates are closed. Catalog submission remains separate; until accepted users install by repository link. No catalog PR has been opened by an agent.
