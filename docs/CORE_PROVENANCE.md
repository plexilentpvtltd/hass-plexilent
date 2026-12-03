# Core provenance

This package starts from the final head of [Core PR #185253](https://github.com/home-assistant/core/pull/185253), `877cbf7fcc2667cf82e68f272476574f09fcbc2c` (verified against the GitHub PR API on 2026-12-03). Core closed the PR after changing its new-integration policy.

The configuration, coordinator, base entity, lights and regression tests were carried forward from that head. Switch, fan and curtain platforms came from Plexilent's pre-existing custom component and now share the updated coordinator/base entity. Domain `plexilent`, config version 1 and device unique IDs are retained.

Marketplace adaptations: version and issue tracker in manifest, repository metadata, self-contained English translations and brand images, independent CI, installation documentation and packaging. No Core quality tier is claimed for this custom integration.

Reauthentication is added as a tested follow-up to the final Core head (which had deferred it). Removing an entry retains the reviewed behavior: no account-wide cloud unlink. Unknown switch/fan power is preserved as unknown rather than shown as off; unknown fan speed is not invented.
