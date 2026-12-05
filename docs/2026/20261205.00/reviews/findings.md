# Findings and corrections

Last updated: 2026-12-05

## AUTHOR-01: Malformed inventory rows could disappear from the parsed set

**Required correction, implemented.** A lowercase/malformed feature checkbox could be ignored by the original inventory expression rather than fail coverage. The parser now rejects every checkbox row that lacks a valid stable ID and description. Added `LEARN-INVENTORY-FORMAT` and its named regression to the required checklist/CI self-test suite.

Sensitivity: [guard removed](../verification/runs/author-sensitivity-001/LEARN-INVENTORY-FORMAT-known-bad.txt) fails the regression; [restored control](../verification/runs/author-sensitivity-001/LEARN-INVENTORY-FORMAT-control.txt) passes. [Run summary](../verification/runs/author-sensitivity-001/summary.json). Isolated-checkout paths were redacted from these derivative logs; no production state changed.

## AUTHOR-02: Resolved in-repository symlink could target git internals

**Required correction, implemented.** Lexical `.git` filtering did not cover a parent symlink resolving into `.git`. `local_path()` now checks both lexical and resolved components. Added `LEARN-GIT-PATH` and actual initializer regression. The initializer refuses the target before writing its first product file.

Sensitivity: [guard removed](../verification/runs/author-sensitivity-001/LEARN-GIT-PATH-known-bad.txt) fails; [restored control](../verification/runs/author-sensitivity-001/LEARN-GIT-PATH-control.txt) passes. The boundary is ordinary checkout safety, not protection against a concurrently hostile filesystem.

## PEER-01: Dangling source symlink collided with a tracked deletion

**Independent P2 defect, builder correction implemented; corrected behavior independently rechecked on the final inputs.** The original `snapshot()` checked existence before symlink identity. A tracked deletion and dangling symlinks to two different nonexistent targets produced identical source hashes while exiting zero. Thirty-three existing native tests passed despite this real CLI defect. Original failed-candidate identities remain in `verification/plan-v1.json` and `review-packet-v1.json`; the independent reproduction is retained under the peer's first run directory.

Builder correction: reject source symlinks before deletion handling. Added `LEARN-DANGLING-SYMLINK` and `test_dangling_source_symlinks_are_not_silent_tracked_deletions`, including two distinct targets and a valid tracked-deletion control. [Old ordering fails](../verification/runs/author-sensitivity-002/known-bad.txt); [restored ordering passes](../verification/runs/author-sensitivity-002/control.txt); [sensitivity summary](../verification/runs/author-sensitivity-002/summary.json). The corrected candidate needs independent re-review and the entire final inventory, not an inherited old pass.

## PEER-02: Native failure evidence escaped the narrow public-pattern scan

**Independent publication blocker, corrected artifact/detector and intended-failure checks independently rechecked on final inputs.** A failed sensitivity log retained a personal absolute interpreter path. The original repository checker did not scan `.txt` or `.cast`, even though those are native evidence formats. The issue was identified by both independent review and a separate full-corpus privacy sweep before any push/publication.

The raw file was preserved privately outside the public checkout; the public derivative is redacted. The detector now includes both native text logs and terminal recordings. Added `LEARN-EVIDENCE-PRIVACY` and an actual subprocess regression proving synthetic personal-path evidence rejects while sanitized controls pass. [Old scan coverage fails](../verification/runs/author-sensitivity-003/LEARN-EVIDENCE-PRIVACY-known-bad.txt); [restored coverage passes](../verification/runs/author-sensitivity-003/LEARN-EVIDENCE-PRIVACY-control.txt); [summary](../verification/runs/author-sensitivity-003/summary.json).

The earlier dangling-symlink known-bad test also left its second subcase with a fixture cleanup error after the first intended assertion failed. Cleanup now uses `finally`. Both known-bad targets fail only intended assertions, with no setup errors; [corrected sensitivity evidence](../verification/runs/author-sensitivity-003/LEARN-DANGLING-SYMLINK-known-bad.txt) and [restored control](../verification/runs/author-sensitivity-003/LEARN-DANGLING-SYMLINK-control.txt) are retained. Older failed/superseded evidence is not erased or misrepresented as clean.

## Execution and integration gaps

- Claude Code exited before any testing/model tool work because its existing OAuth session had expired and could not refresh. No credential changes or paid retries were performed. A different qualified harness is being checked; no cross-harness pass is claimed until real evidence returns.
- Remote GitHub CI cannot be observed before an authorized push. Local checks do not claim that remote matrix ran.
- Protected CI reporting, authenticated human approval, browser/mobile drivers and Isaac Sim integration are documented project-adoption obligations, not configured or exercised capabilities of this CLI repository.

The first two observations are labeled author review, not independent findings. Final dispositions and evidence freshness will be recorded after non-author rechecks. No optional note waives a required check.


## Final independent disposition

The [final outside review](peer-003/outside-review.md) resolves both peer P2 findings for the exact final local candidate; [distinct final verification](peer-003/final-verification.md) records 35/35 native tests and 90/90 consumer assertions, with actual recordings and retained cleanup/effects. No unresolved local product finding remains. Integrated readiness stays **BLOCKED** by missing required cross-harness execution, not waived by the local pass.
