# Independent corrected-candidate review — superseded local attempt

Last updated: 2026-12-05

Actor `peer-verifier`, Codex, context `peer-context-001`, non-author. Candidate source SHA-256 `486b0cd3784250b66059350931a48b210d72c928906573f7ec753b6255706e79`; HEAD `0edcc4aadd1e5923546e5a17f83a0e2acccf1408`; accepted plan SHA-256 `5514ea3a9956a6ca888b94b94b1117a73f4896d4d79eccb037b6e7edd496ffe8`; recipe SHA-256 `a613a35f80e3515c1d2cd3b0acab80eb0c90cbe7c01b2bda66128e6789cfe720`.

## Recheck PEER-001

The builder moved source-symlink rejection before existence/deletion handling and added `LEARN-DANGLING-SYMLINK` to the required inventory. Independent actual CLI now rejects a dangling link for the intended reason. Original source deletion and mode/content/addition changes still invalidate the snapshot; restoring source restores its original identity. Native regression passes. PEER-001 product behavior is corrected on this candidate.

## Blocking finding PEER-002 — P2 public-evidence coverage gap

The repository's public-pattern detector scans authored `.md`, `.py`, `.json`, `.yml` and `.example` but not supported native `.txt` and `.cast` evidence. A retained author sensitivity `.txt` report contains a private account-path value. The narrow repository checker nevertheless passes. The independent [expanded scan](../../verification/runs/peer-002/expanded-public-patterns.json) names the flagged artifact without reproducing the value; 80 candidate/evidence files were inspected and one artifact flagged.

Expected: every retained public evidence format is checked for the existing supported private-path/credential patterns, and the public artifact contains no personal path. Actual: the supported text evidence format bypasses the check. Returned to builder. Required closure: privacy-safe public derivative with raw provenance retained privately as appropriate, executable detector coverage, stable learned regression and intended-bad/restored-control evidence. No product or evidence file outside this reviewer's owned directories was changed by the reviewer.

The author known-bad symlink regression also reports a second-target setup error after its first intended assertion failure because teardown is after the assertion. The first failure demonstrates sensitivity, but the two-target run must not be described as two clean intended failures. Builder was asked to make fixture teardown unconditional. Independent original reproduction separately demonstrated both unsupported destinations.

## Distinct runtime and final verification

Local CLI execution **PASS**: 84/84 explicit assertions across 70 real subprocess commands, including all public help/version/init/snapshot/gate/recording boundaries, negative metadata invariants, independent file/effect readback and owned cleanup. Native checks **PASS**: 34/34 tests, zero failures/errors/skips. Repository's narrow check **PASS**: 60 source hashes. [Consumer recording](../../verification/runs/peer-002/consumer.cast), [native report](../../verification/runs/peer-002/consumer-report.json), [unit report](../../verification/runs/peer-002/quality.json), [input and retained-proof audit](../../verification/runs/peer-002/input-audit.json).

Final complete-candidate verdict **FAIL** pending PEER-002 closure. This attempt is retained as superseded and must not be promoted as a final passing complete-inventory run. Overall two-harness verified-READY is independently **BLOCKED**: no cross-harness run has executed; account/tool limitations were reported by the integration owner. No second-harness identity or success is fabricated.

Extra advisory full-diff whitespace check exited 2 for original upstream CRLF/trailing whitespace. Authored-only diff check exited 0. Pinned upstream bytes should remain intact; this advisory is nonblocking and its truncated native-output limitation is disclosed in the input audit. Remote GitHub CI and consumer web/mobile/robotics runtime remain unobserved, not passes.
