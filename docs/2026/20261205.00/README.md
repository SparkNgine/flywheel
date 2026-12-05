# 20261205.00: Initial Flywheel stack

Last updated: 2026-12-05

## Decision and publication state

**Independent local peer: PASS. Integrated two-harness readiness: BLOCKED.** The project owner explicitly authorized source check-in to GitHub on December 5, 2026. The approved publication target is working branch `20261205.00`, not a main-branch merge or production release. This dossier preserves the original pre-commit verification inputs and their truthful blocked verdict. Git history and the source-publication record identify the later checked-in artifact; no claim is made that its commit hash was the earlier tested HEAD. Do not promote source publication into release approval.

Required alternate-harness execution could not start: Claude Code's existing OAuth session expired; Google rejects the installed Gemini CLI client as unsupported for the existing account. No credentials, installations or global settings changed. [Blockers and resume condition](verification/cross-harness-blockers.json). Owner: `human-account-owner`; executor handoff: `cross-verifier`. Remote GitHub CI remains unobserved before authorized submission.

## Delivered scope

- Self-contained [portable engineering contract](../../../ENGINEERING_OVERLORD.md) with all five steps, actual development surfaces, complete regression inventory, independent/cross-harness roles, sandbox/human one-way-door control and executable learning.
- [Combined verification skill](../../../skills/flywheel-verify/SKILL.md), [feature inventory](../../testing/FEATURES.md), [required/learned checklist](../../testing/CHECKLIST.md), [complete CLI recipe](../../testing/features/complete-flywheel.md), domain/CI/evidence/adoption guides and templates.
- Standard-library initializer, content snapshotter, fail-closed metadata gate and actual terminal recorder. They do not authenticate people, automatically drive consumer apps or authorize deployment.
- README, gitignore, contribution/security guidance and preserved original MIT license. Sixty compatible pinned source/license files include 26 skill snapshots. Restricted Claude Security content is excluded; bounded download/read/runtime scope is explicit in [provenance](../../provenance.md).

[Accepted scope](scope.md); [requirement map](verification/requirements-coverage.md). Public records use role-based IDs, no private company examples or personal execution profiles.

## Frozen inputs and ownership

Base/HEAD: `0edcc4aadd1e5923546e5a17f83a0e2acccf1408`, plus staged new implementation. Tested source SHA-256: `0a464f39789deb10e89a50c7ae95763c3261a9b8f51d8242ba61c98587e82e6e`; runtime `source-cli/python-3.14.3`. This identifies actual staged content, not merely the license-only HEAD tree.

Accepted [plan](verification/plan.json) SHA-256: `351e90f4829ffcbb5e236b48502e36f2984fb83008de71272e8835d4ee9f4675`. [Review packet](verification/review-packet.json) binds scope, recipes and inventories. Seven features and eleven required checks include four learned regressions. Actual tool/driver and environment/configuration/fixture identities: [peer identity](verification/runs/peer-003/identity.json).

Builder: `builder`, Codex, `build-context`. Independent non-author: `peer-verifier`, Codex, fresh `peer-context-001`, qualified for Python/git CLI and source review. The peer separately performed outside review and runtime/final assessment, without implementing fixes. Missing seat: `cross-verifier`. Reconciliation owner: `integration-owner`.

## Final observed local results

| Required local category | Observed result | Native evidence |
| --- | --- | --- |
| Unit/integration/regression | 35/35 native tests; zero failures/errors/skips | [quality](verification/runs/peer-003/quality.json), [actual recording](verification/runs/peer-003/native-tests.cast) |
| Actual complete CLI consumer workflows | 90/90 explicit assertions; 76 actual subprocess actions | [consumer report](verification/runs/peer-003/consumer-report.json), [recording](verification/runs/peer-003/consumer.cast), [actions](verification/runs/peer-003/action-log.json) |
| Effects and cleanup | State independently read back; owned fixtures removed; proof retained | [effects](verification/runs/peer-003/effect-readback.json), [final cleanup](verification/runs/peer-003/final-cleanup.json) |
| Guard sensitivity | Intended-bad rejection/restored controls; actual zero-selected runner rejects | [sensitivity](verification/runs/peer-003/sensitivity.json), [zero-run control](verification/runs/peer-003/zero-run-sensitivity.json) |
| Hashes, license, links/JSON/public patterns | 60 vendor hashes match, original license unchanged, expanded text/recording detector passes | [input audit](verification/runs/peer-003/input-audit.json), [publication check](verification/runs/peer-003/final-publication-check.cast) |
| Product/architecture/quality/verification/gate-integrity/security-privacy | Substantive independent source/evidence review passes locally | [outside review](reviews/peer-003/outside-review.md) |
| Distinct final verification | Local peer PASS; integrated two-harness BLOCKED | [final assessment](reviews/peer-003/final-verification.md), [canonical receipt](verification/receipt.json) |

Actual build/package proof is interpreted-source execution on Python 3.14.3/Darwin. No compiled package, database migration, browser application/accessibility flow, mobile app, load benchmark, GPU simulator or physical robot ships here; those executions are N/A, not passes. The Linux Python 3.11/3.14 remote matrix is pending, not inferred. Protected reporting/human approval infrastructure is specified, not configured. Optional upstream skill validation lacks PyYAML; this skill's exact two-literal-scalar frontmatter passed a bounded stdlib check, [recorded separately](verification/skill-validation.json), without installing dependencies.

## Failures, corrections and learning

Original candidate: 33 passing native tests, but independent CLI use found a dangling-symlink/deletion hash collision. Next candidate: 34 native tests and 84 consumer assertions passed, but evidence review found a personal interpreter path and detector gap for `.txt`/`.cast`. Both were returned to the builder, corrected, turned into required learned checks and independently rechecked. Failed/superseded [peer-001](reviews/peer-001/initial-review.md) and [peer-002](reviews/peer-002/intermediate-review.md) records remain, not relabeled green.

Two author-found gaps also became checks: malformed inventory rows and symlinked git-internal initialization targets. [Findings and sensitivity proof](reviews/findings.md) cover all four learned checks. An earlier bad-case test had a secondary cleanup error; retained older evidence is superseded by intended-assertion-only proof. Sensitive raw provenance is privately preserved outside the public checkout; its public derivative is redacted. No private value is repeated here.

Optional full-diff whitespace checking failed on original upstream bytes; preserve those pinned snapshots. Authored code/prose checks pass when original vendor snapshots and verbatim native-run artifacts are excluded. The broader final staged diff also flags trailing whitespace emitted by native unittest failure output; those retained observations are not normalized to manufacture green. The advisory result and output-retention limitation are disclosed in the peer review, not hidden or normalized away.

## Handoff

The [canonical receipt](verification/receipt.json) must reject this incomplete one-seat result. [Actual independent one-seat rejection](verification/runs/peer-003/real-one-seat-gate.cast) is retained. Obtain a qualified authorized different-harness executor, run the exact final plan and complete inventory, retain native evidence, and reconcile fresh outside/final verification. Until then no verified-READY or human production approval request is justified. Source-only commit/push to the working branch has now received explicit owner authority; merge, release and deployment have not.
