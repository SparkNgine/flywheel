# Independent initial review — peer-verifier

Last updated: 2026-12-05

Actor: `peer-verifier`; harness: Codex; context: `peer-context-001`. Non-author: no product, tests, plan, policy or acceptance edits were made by this reviewer. Review source was the complete new authored CLI/test/documentation set and staged additions against `origin/main`; vendor bodies were not exhaustively read. Their 60 pinned hashes and declared license boundaries were inspected instead.

Initial candidate: HEAD `0edcc4aadd1e5923546e5a17f83a0e2acccf1408`, source SHA-256 `f89f1a312d9f716573effe8f580a9e47e82c4589fb99b782a3460445249a9f79`; accepted plan SHA-256 `1cb0db22300eab1d1d0745b458864d688d8d4c4caa668edf1ece55b2cc99b901`; recipe SHA-256 `a613a35f80e3515c1d2cd3b0acab80eb0c90cbe7c01b2bda66128e6789cfe720`.

## Blocking finding PEER-001 — P2 product defect

`scripts/flywheel.py:snapshot` checks `path.exists()` before `path.is_symlink()`. A dangling source symlink is therefore encoded as a deleted tracked file rather than rejected. Two different dangling link destinations and deletion share a source hash. This violates the explicit all-source-symlinks-require-adapter contract and omits actual filesystem state from candidate freshness.

Reproduce in an owned git repository: commit `source.txt`; unlink it and call actual `snapshot`; replace it with a symlink to `missing-target-a` and call `snapshot`; replace the link with one to `missing-target-b` and call `snapshot`. Expected: both link calls reject for unsupported source symlink. Actual: all three calls exit 0 with the same hash. Recorded evidence: [actual CLI reproduction](../../verification/runs/peer-001/symlink-repro.cast), [minimal driver](../../verification/runs/peer-001/repro.py).

Disposition: returned to builder, not repaired by verifier. Requires structural symlink rejection before existence/deletion classification, a stable learned regression, intended-bad rejection, restored control and complete final rerun.

## Source review assessment

Product: the single-file contract is portable and explicit about five steps, non-author execution, same/cross-harness duties, real recording/effects, full inventory, sandbox proof and separate human release authority. Skill and adoption instructions accurately distinguish copied policy from configured enforcement. CLI feature inventory covers the three commands plus help/version/errors and recording.

Architecture: dependency-free validation, source identity, local path checks and initializer are small readable boundaries. Native quality checks are honestly separate from independent receipts. Change-dossier exclusion avoids circular hashes but depends on review/trusted CI to keep executable inputs outside excluded paths; that limit is documented. PEER-001 makes snapshot architecture incomplete until corrected.

Code quality: no subprocess shell evaluation, no dependency installation or global mutation. The initializer preflights all targets and rolls back its newly written files on failure. Errors fail nonzero. Narrow detector limitations are stated. No previously existing tests were deleted or disabled; the diff consists of additions. No focused/skipped tests, continue-on-error or automatic-success release stub were found. The consumer CI example deliberately fails until configured.

Verification/gate integrity: native 33/33 tests passed with zero skips/failures/errors, but PEER-001 escaped those tests. The independent negative control demonstrates why test-suite success cannot substitute for actual workflow qualification. A full corrected candidate must still be tested. Invented fixture records are clearly labeled synthetic validation inputs, never product observations. Outside review and distinct final verdict remain separate obligations.

Security/privacy: repository-relative traversal/escaping symlinks and `.git` are guarded; trusted-writer/concurrency limits and unauthenticated actor strings are explicit. Output recordings are not secret-filtered, and artifacts must be inspected. No release/deployment/push/global operation was performed. The retained vendor corpus has explicit MIT/Apache licenses/notices, immutable URLs and excluded restricted material; 60 hashes passed. This is a bounded attribution/integrity review, not a legal opinion or exhaustive third-party body audit.

## Distinct runtime/final verification — initial candidate FAIL

Native self-tests: 33 selected/executed, 0 failures/errors/skips, exit 0; [recording](../../verification/runs/peer-001/native-tests.cast), [native JSON](../../verification/runs/peer-001/quality.json). Repository checks: 60 source hashes, 23 authored Markdown files, exit 0; [recording](../../verification/runs/peer-001/repository-check.cast). Independent actual snapshot reproduction: two unsupported symlink cases unexpectedly exit 0. Therefore initial candidate is **FAIL**, not verified-READY. Initial run is a preserved failed attempt, not a passing complete-inventory run.

Observed tools: Python 3.14.3; git 2.50.1 (Apple Git-155). Scope is local CLI/source/docs only. Remote GitHub CI, separate cross-harness execution and consumer browser/mobile/robotics integrations are not established by this review.
