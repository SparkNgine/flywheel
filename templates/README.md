# Templates

Last updated: 2026-12-05

- [FEATURES.md](FEATURES.md): starter human-readable feature inventory. Replace it with the complete actual product inventory.
- [CHECKLIST.md](CHECKLIST.md): required checks, including learned failures. Keep stable IDs; map every row to a required machine scenario.
- [plan.json](plan.json) and [receipt.json](receipt.json): explicit non-passing record shapes for the [gate](../scripts/flywheel.py). Never turn placeholders into guessed observations.
- [run.json](run.json): one actual independent scenario execution; visual surfaces replace terminal recording with screenshots/video. [approval.json](approval.json): separately authenticated human exact-artifact approval metadata, never an approval by itself.
- [work-packet.md](work-packet.md): scope, scenario/runner handoff, review, feedback and release record contracts.
- [verification.yml.example](verification.yml.example): CI wiring example, not an activated release workflow or qualified platform driver.

JSON is used for machine plans so the bundled gate has no YAML dependency. Markdown remains the concise human inventory and checklist. Hashes prevent silent edits; outside review and trusted reporting establish whether the inventory and observations are truthful.
