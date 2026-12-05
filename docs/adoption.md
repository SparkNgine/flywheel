# Adopt Flywheel without pretending a policy is a runtime

Last updated: 2026-12-05

## Minimal portable mode

Copy `ENGINEERING_OVERLORD.md` alone. Explicitly load it through the target harness's repository instruction entry point and give it to each authorized worker. Preserve existing stronger requirements. This mode requires project-specific execution and records; it does not have an automatic gate.

## Assisted repository mode

Run the initializer from a Flywheel checkout against an existing repository. It writes only the four reported new files and refuses collisions. If the project already has inventories or a verification skill, reconcile manually instead of overwriting. It does not modify `AGENTS.md`, `CLAUDE.md` or `GEMINI.md`.

Replace example feature rows with the complete real product inventory. Discover routes, menus, commands, exports and supported platforms. Add every existing learned regression to the checklist. Write actual feature recipes and a runner guide with Launch/Doctor/Drive/Evidence/Cleanup and a demonstrated known-bad failure. Do not copy Flywheel's own CLI recipes into an unrelated app.

If desired, copy `scripts/flywheel.py` for `snapshot`/`gate` use. Its `init` command requires the full distribution's policy/templates/skill paths; a standalone copied script supports only snapshot/gate. Copy `scripts/record_terminal.py` only when its actual output-recording workflow fits. No dependencies are installed by these scripts.

## Harness loading

The combined [skill](../skills/flywheel-verify/SKILL.md) uses portable `SKILL.md` frontmatter and repo-relative discovery instructions. Install/copy it only within authorized scope. Harnesses differ in native skill locations and discovery rules; inspect the current target's documentation and effective loaded instructions. `.agents/skills/` is the initializer's neutral delivery location, not universal auto-discovery.

Use native context entry points to read `ENGINEERING_OVERLORD.md` and the skill's actual path. Do not assume a nested source snapshot under `third_party/` is an installed skill, or that a parent command propagates to a worker. Explicitly supply the work packet, gate inventory, ownership, allowed effects and evidence destination.

## Runtime qualification

Qualify each required host and surface independently. A browser driver is not an Android emulator; Android Studio does not provide an iOS Simulator; generic Ubuntu CI does not provide an Apple runtime or a configured Isaac Sim GPU environment. Record actual tools, versions, models/harnesses, account availability, resource leases, roles and permitted actions. Unknown mappings remain unassigned.

## CI and release qualification

Follow [CI integration](ci.md). Require complete feature/check inventory evaluation, authenticated independent receipts, outside review and final verification. Preserve failures. Independently review gate/inventory/acceptance changes and prove bad inputs fail. Configure protected human production approval separately. No Flywheel release runner, account, browser integration, mobile emulator or simulator is preconfigured by these files.

State adoption precisely: policy copied; inventories drafted; recipe qualified for a named surface; local gate passing; remote CI observed; independent verification complete; release approved; deployment observed. Those are separate milestones.
