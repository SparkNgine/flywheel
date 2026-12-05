# Provenance and methodology choices

Last updated: 2026-12-05

Flywheel's original contract, skill, tooling and templates synthesize public methods and project-neutral engineering requirements. No private company material, agent identities, execution profiles or knowledge-store metadata are part of this repository. Existing MIT licensing is preserved. Upstream authors and notices remain in the inert source snapshots.

## Source map

| Source | Pinned input | Adopted idea | Important boundary |
| --- | --- | --- | --- |
| pstack, in `cursor/plugins` | Create/maintain verification skill, correct, verification principles and formal-method references | Launch/Doctor/Drive/Evidence/Cleanup; feature recipes; real effects; verify the verifier; executable prevention | A starter feature map is not complete release coverage. A generated skill is not qualified until actually executed. |
| gstack | QA-only, functional/browser verification, test-audit and review/release references | Report-only verification; preserve failures; public-boundary contracts; valuable regression tests; native effects | Do not inherit auto-install, telemetry, bookkeeping or shipping behavior. Repair stays with the builder. |
| Superpowers | Verification-before-completion and test/review references | Fresh observable evidence before completion; intended-failure regression proof; substantive review | Valid pinned evidence need not be rerun merely to satisfy a ritual. Model agreement is not proof. |
| Anthropic skills/plugins | Webapp-testing; code-review and pr-review-toolkit snapshots | Browser reconnaissance, real interaction, recorded evidence, behavioral test-coverage and failure-path review | Do not mandate `networkidle` or headless mode for every app. Restricted Claude Security content is excluded. |
| OpenAI curated skills | Playwright, interactive Playwright, screenshots, CI repair and security references | Real browser snapshots/interactions; stale-reference recovery; traces/screenshots; native CI evidence | Downloading text does not qualify tools or permit automatic package installation. |
| Gemini CLI | Public contributor TUI-tester/code-reviewer skills and skill docs | Real terminal observations, isolated configuration, structured source review | Contributor-local dependencies are not bundled; broad daemon cleanup/trust bypass instructions are not adopted. |
| Official Google docs | [Gemini skills](https://geminicli.com/docs/cli/skills/) and [Antigravity skills](https://antigravity.google/docs/skills/) | Confirmed skill-documentation/discovery path | Documentation availability is not discovery or qualification of a dedicated universal verification package. |

Every redistributed file has a pinned commit and SHA-256 in [the source manifest](../third_party/source-manifest.json). Immutable source URLs are there rather than duplicating mutable `main` links. The official-doc pages are discovery references fetched December 5, 2026, not copied licensed prompt content.

## Coverage and exclusions

Seven repository catalogs were examined. Sixty compatible source/license files are retained, including 26 `SKILL.md` snapshots. Twelve selected methodology documents were fully read for synthesis; capture and reading are recorded separately. Other source bodies, helpers, dependencies and every marketplace entry were not exhaustively read, downloaded or runtime-audited. This project does not claim a universal marketplace scrape.

Claude Security's prompt license is restricted. Its CI-review prompt, license and notice are absent from the redistributed corpus; the manifest records the exclusion without prompt text. Catalog-only metadata and the mixed-license OpenAI catalog README were used for discovery, not vendored as verification skills. Missing optional NOTICE paths in individual skills are recorded as lookup gaps, not fabricated notices. The attempted Google extensions repository returned 404; official documentation supplied a second path. A dedicated official Antigravity verification package remains **not established**, not declared nonexistent.

## Deliberate Flywheel changes

- A **complete** feature and learned-check inventory is required for every production candidate, not only changed-code smoke tests or a seeded subset.
- Independent same-harness **and** cross-harness execution are required. Claude-authored work specifically includes Codex. Different model labels do not satisfy a missing harness.
- Source review, runtime verification, final integration reconciliation, production approval and post-release observation are distinct duties/states.
- Each feedback item needs an executable check and demonstrated rejection, even on its first occurrence. Prose-only learning is unfinished.
- The local gate checks integrity and declared completeness, not authenticated identity or truth. Trusted CI and human-controlled production credentials own that boundary.
- No framework default authorizes installs, paid loops, remote code disclosure, pushes, messaging, publication, deployment or physical trials.

This source register documents a synthesis, not upstream endorsement or equivalent runtime behavior across coding harnesses.
