# Independent outside review — final local candidate

Last updated: 2026-12-05

**Outside source/evidence review: PASS for the named local scope. Overall two-harness verified-READY: BLOCKED.** This is not publication, push, release or deployment approval.

## Reviewer and frozen inputs

Reviewer `peer-verifier`; actual harness Codex; separate context `peer-context-001`; capability `python-git-cli-and-source-review`. The reviewer authored no product code, tests, policy, plan or acceptance and made no product fixes. Only assigned evidence/reviews and owned disposable fixtures were written. The same eligible non-author separately performed runtime/final verification; that verdict is in [final-verification.md](final-verification.md).

- Base/HEAD: `0edcc4aadd1e5923546e5a17f83a0e2acccf1408`. Candidate includes the staged new implementation, not merely the old HEAD tree. Complete change boundary: `git diff --cached origin/main`; live source identity was independently read back repeatedly.
- Final source SHA-256: `0a464f39789deb10e89a50c7ae95763c3261a9b8f51d8242ba61c98587e82e6e`; build/runtime `source-cli/python-3.14.3`.
- Accepted plan SHA-256: `351e90f4829ffcbb5e236b48502e36f2984fb83008de71272e8835d4ee9f4675`.
- Accepted scope SHA-256: `6e368db95752d84f6fe84ec2f9a7aa61e94ff5f36a308e0107dc59b85f950e18`; recipe SHA-256: `a613a35f80e3515c1d2cd3b0acab80eb0c90cbe7c01b2bda66128e6789cfe720`.
- Environment/config SHA-256: `08636522ad8a752ec2991d6eaf806d9a7a87ddf9518e6726e7d79f761e4df50c`; fixture-profile SHA-256: `729acd34d40bdf2f5a249867cdac7b30b3d9567a5dcd3c1158c41436ae5ccc0e`. Their exact files match the accepted plan.
- Observed tools: Python 3.14.3, Darwin, git 2.50.1 (Apple Git-155). Actual independent driver and synthetic setup source hashes are retained in [identity.json](../../verification/runs/peer-003/identity.json). No private machine/account identifiers are required for these public records.

## Source/evidence actually reviewed

Read all authored implementation modules (`flywheel.py`, repository checker, terminal recorder, quality runner), all test/fixture modules, root README/instructions/contract/contribution/security/gitignore, the combined verification skill, all authored adoption/domain/evidence/CI/provenance/testing guides, all starter templates and active/example workflows, the accepted scope/plan/review packets, learned-check changes and relevant previous failure/sensitivity reports. Re-reviewed the changed symlink guard, unconditional regression fixture cleanup, evidence-format scan and real subprocess privacy regression on the final candidate.

The 60-file inert vendor corpus was checked against pinned hashes/byte counts, retained license/notice boundaries and exclusions. It was **not** exhaustively body-read or runtime-audited. Existing root MIT license is byte-identical to the original base. Current upstream network content, every marketplace item and upstream dependency behavior were not independently re-fetched or certified.

## Product — PASS

The portable single-file contract contains all five requested steps: non-builder real caller/UI execution and retained recording/effects; complete feature/learned-check inventory; independent peer plus another harness and return-to-builder repair; sandbox proof before exact-artifact human release authority; executable learning with intended-failure sensitivity. Platform distinctions prevent CLI/library claims from being promoted to browser/mobile/physical-robot proof.

The copied skill is usable by a fresh non-author context and names actual recipe discovery, identity/independence, owned resources, evidence, defect handback and missing-capability blockers. It was consumed in this assignment, including returning both discovered bugs without editing the product. Initializer effects match the four documented files and preserve unrelated bytes/native instructions. Templates and adapters clearly distinguish examples from configured infrastructure.

## Architecture — PASS

The v1 boundary is a dependency-free local metadata consistency validator, not a test executor, identity provider, sandbox or deployer. The source snapshot covers relevant paths/bytes/modes and tracked deletion; change dossiers are deliberately separately hashed to avoid circularity. Acceptance, recipe, inventories and evidence are independently pinned. Ignored/external/build/service inputs and trusted-writer/concurrency limits are explicit.

All initializer targets are preflighted; new files are opened exclusively and invocation-owned files are rolled back on failure. Repository traversal, escaping links and `.git` targets are rejected. Source symlink rejection now precedes deletion classification. Local records cannot impersonate authenticated CI or human authorization; no command itself publishes or deploys.

## Code quality — PASS

The implementation remains small and readable, uses Python standard library plus git, and does not evaluate a subprocess shell. No dependency/global install/configuration or service mutation occurs. Error paths are nonzero. Native test selection is positively counted and rejects zero selection. New regression cleanup uses `finally`, so the bad guard produces two intended assertion failures without a later setup error.

The complete staged change is additive; no old tests were deleted, focused or skipped and no threshold/golden was weakened. No `continue-on-error`, swallowed required failure or successful release placeholder was found. The consumer workflow example intentionally exits nonzero until configured. Active CI is honestly labeled an implementation-quality lane, not independent release enforcement.

## Verification and inventory — PASS locally

All 7 features and 11 required/learned checks map to the required `complete-flywheel` scenario. Public commands/help/version/invalid input, initializer success/repeat/collision, policy/skill consumption, source determinism/content/additions/deletions/mode/ignored/dossier behavior, symlink boundaries, metadata gate and output recording were exercised. No maintained CLI feature was dropped to obtain a pass.

Final evidence contains 90/90 independent consumer assertions from 76 actual subprocess actions and 35/35 native unit/integration/regression tests, zero failures/errors/skips. An additional actual quality-runner copy rejects zero-selected tests (exit 1) and accepts a nonzero control (exit 0). Native reports/recordings and independent effects/cleanup survive disposable-repository cleanup. [Consumer report](../../verification/runs/peer-003/consumer-report.json), [native quality](../../verification/runs/peer-003/quality.json), [recording](../../verification/runs/peer-003/consumer.cast), [zero-run sensitivity](../../verification/runs/peer-003/zero-run-sensitivity.json).

Applicable: product/architecture/quality/security review; unit, integration/contract, CLI end-to-end, learned regression, interpreted execution/build, local static/link/JSON/hash/public-pattern validation, failure/recovery and cleanup. N/A: separate compiled package, database migration, web accessibility, load benchmark, native consumer mobile/GPU/robotics/physical-hardware execution, because none ships here. No performance/concurrency guarantee was invented; concurrent hostile filesystem writes are outside the documented trust boundary. Linux/Python 3.11/3.14 remote matrix is unobserved until authorized submission, not a local compatibility pass.

## Gate integrity — PASS locally

Actual gate subprocesses accept consistent explicitly synthetic metadata and reject missing second harness, author/shared context, missing capability, omitted/optionalized coverage, empty/duplicate/malformed inventory, zero counts/native failures, stale candidate/plan/recipe/environment, missing/tampered/escaping proof, missing sensitivity, missing outside/final verdict, unresolved findings and unbound/non-human production records for the intended reasons. Synthetic actor/native records are adversarial validator inputs, never proof those actors executed a product.

Required coverage only expanded through four stable learned checks; no acceptance was weakened. Allowing another genuinely different available harness for a Codex builder does not waive the two-harness requirement. Here that requirement remains unsatisfied. A local passing peer run and source review cannot fill an unavailable cross-harness seat.

## Security/privacy — PASS for declared local scope

PEER-002 showed the old detector omitted supported `.txt`/`.cast` native evidence. The builder redacted the public derivative, retained raw provenance outside the public checkout, added detector coverage and `LEARN-EVIDENCE-PRIVACY`. Independent real checker subprocesses now reject both synthetic native formats for the intended private-path pattern and accept sanitized controls. The current public checkout passes the expanded detector, including retained old evidence. This is bounded pattern/privacy review, not a comprehensive secret scan or legal/security certification.

No external services, messages, installations, credentials, production resources, GitHub push, commit, publication, deployment or hardware were touched by this reviewer. Vendor licenses/notices and restricted-source exclusion remain intact; all 60 local source hashes match.

## Findings and dispositions

- **PEER-001, P2, product defect — resolved/rechecked.** Dangling symlinks collided with deletion and changed link targets were omitted. Builder reordered rejection, added learned regression, and proved restored-order failure sensitivity. Independent final CLI rejects two dangling targets and a live in-repo source symlink for the intended reason; ordinary/deleted-source controls remain correct. Original failed [review](../peer-001/initial-review.md) and [recording](../../verification/runs/peer-001/symlink-repro.cast) remain.
- **PEER-002, P2, public-evidence detector gap — resolved/rechecked.** Supported native evidence bypassed privacy checking. Expanded guard, actual subprocess regression, learned inventory entry, bad/control proof and redacted public artifact close the observed gap. Superseded [review](../peer-002/intermediate-review.md) and [filename-only scan](../../verification/runs/peer-002/expanded-public-patterns.json) remain without the private value. [Final independent controls](../../verification/runs/peer-003/sensitivity.json).
- **Advisory, nonblocking:** full-diff whitespace check exited 2 on original upstream CRLF/trailing whitespace; authored-only check exits 0. Preserve pinned upstream bytes. The earlier tool display truncated the vendor whitespace report; that output-retention limitation is disclosed in [input audit](../../verification/runs/peer-003/input-audit.json), not reported passing.

No unresolved local product finding remains. **Overall readiness is BLOCKED**, owner `integration-owner`, missing executor `cross-verifier`: no different coding harness has completed the accepted required inventory. Remote CI and trusted protected approval/reporting integrations are also not observed/configured by this work. Next eligible action is to obtain an authorized capable independent cross-harness execution and reconcile exact final evidence; not publication or deployment.
