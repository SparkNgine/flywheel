# Flywheel runner and qualification guide

Last updated: 2026-12-05

The actual current product is a portable policy/skill plus a standard-library CLI, not a running web/mobile/robotics service. The [complete recipe](features/complete-flywheel.md) covers all maintained [features](FEATURES.md) and [checks](CHECKLIST.md).

Eligible execution requires Python 3.11+, git, a local isolated repository and fresh non-author context. Record actual interpreter/harness versions and input identities. The initial development host's successful author runs qualify only that observed host/version; CI's Python 3.11/3.14 Linux matrix remains unobserved until an authorized push triggers it. Do not invent account or machine availability for other harnesses.

Every PR requires an independent same-harness peer, an independent cross-harness executor, substantive outside review and distinct final verification. The actual roster belongs in the accepted change plan; generic role labels are not proof assignments exist. Missing account/tool/capability stays blocked.

Launch/Doctor/Drive/Evidence/Cleanup instructions, sensitivity controls and owned-resource limits are in the complete recipe. Qualification records live in the [yearly change index](../2026/README.md). No new global tool, service, private account, browser profile, production resource or deployment permission is needed for Flywheel's CLI workflow.
