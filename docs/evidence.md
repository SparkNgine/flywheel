# Evidence and trust model

Last updated: 2026-12-05

## Plan and final receipt

The [gate implementation](../scripts/flywheel.py) is the executable v1 record contract. See [starter shapes](../templates/README.md) and the isolated fixtures in [tests](../tests/test_gate.py) for examples. Test fixtures deliberately invent records to test validation; they are never consumer-product evidence.

The accepted plan binds source revision and content SHA-256, actual build/runtime ID, implementation author IDs/harnesses/contexts, acceptance artifact, Markdown inventories, required scenarios, recipe digests, independently stated oracles, capabilities, eligible verifiers, environment/config/fixture hashes, remote routing and one-way doors. Keep its bytes immutable after acceptance; changes require explicit new acceptance and fresh affected verification.

Author and executor `harness` values must name one of the supported coding harnesses: `claude`, `codex`, `gemini` or `grok`. The gate case-folds them, treats spaces/underscores as hyphens and resolves known aliases (`claude-code`, `codex-cli`, `openai-codex`, `gemini-cli`, `grok-cli`) before applying the same-harness, cross-harness and Claude-requires-Codex rules. Unknown names fail closed; a different model inside the same harness is not a different harness. Inventory rows are any Markdown task-list item, including nested and blockquoted ones. Every checkbox-like token in an inventory file (a bracketed `x`/`X` or Unicode whitespace character) must be the box of exactly one valid row, so a box on another line or later in a row's line fails the gate rather than disappearing from coverage. Any HTML `input` element fails the gate outright instead of being parsed. The rule is deliberately fail-closed, so inline code or link text that looks like a box (for example `[x]`) also fails; keep such examples out of inventory files. Ordered-list markers use ASCII digits only. Inventory text is split only on Markdown line endings; a leading byte-order mark is ignored.

Each final run records a unique ID, scenario, actual executor, candidate/plan/recipe/environment identities, timezone-bearing start/end, positive native count, native exit, passing predicate decision, action/native/effect/cleanup artifacts, actual recording, sensitivity proof when required, and cleanup status. Visual surfaces require a screenshot or video; nonvisual surfaces require actual output recording or video. The native-report artifact carries relevant assertions, counts and failures, not just the number declared in JSON. Native APIs without test-runner counts use a counted set of explicit observed assertions; an undocumented guess is not a count.

The final receipt contains **only final evaluation runs**. Retain previous failures, corrections and retries separately under append-only run IDs and link them in `prior_attempts`; never overwrite them. Outside review and final verification each record their own candidate/plan-bound verdict and artifact, even if one qualified non-author performs both. Findings need dispositions; resolved blocking findings require recheck artifacts. Missing required results stay blocked.

For `--stage production`, the gate additionally requires a separately supplied approval record with human actor/type, `decision: approve`, exact candidate, plan SHA-256, receipt SHA-256, named production environment matching the accepted plan, timezone-bearing approval timestamp, and the complete exact `one_way_doors` array including scopes. This is a record consistency check, **not authorization**. Do not request this approval before independent verification passes.

## Candidate identity and circular evidence

`snapshot` hashes a sorted manifest of git-tracked plus nonignored untracked source paths, bytes and mode. Deleted tracked files participate. It records `HEAD` separately and rejects source symlinks and submodules until a project-specific adapter handles them. It excludes change dossiers matching `docs/YYYY/YYYYMMDD.xx/`, preventing plan/receipt/evidence circular hashes. Acceptance, inventory, recipe, review and evidence bytes are independently hashed. Do not hide executable product inputs or build scripts in dossiers; code review and trusted CI must enforce that placement rule. Source content hashes are not deployed binary digests: build/container/app IDs and their provenance still need qualified executor readback.

Ignored files, external dependency resolution, environment variables, remote services, compilers, generated bundles and external fixtures are not magically included in a source snapshot. Record their relevant identities in recipes, environment profiles and native reports; qualify the actual built artifact. A changed `HEAD` or source content invalidates the bundled gate record. Evidence-only additions in an excluded dossier can retain the tested source hash, but their own references must be refreshed. Do not assert that an evidence-only follow-up commit executed when only its unchanged code snapshot did.

## What metadata checks cannot establish

An author can forge identity strings, SHA-256-consistent fake artifacts, counts, timestamps and approval JSON. Hashes establish integrity against a pinned expected value, not truth or authority. The local gate cannot prove that a recording shows the claimed test, a named actor actually ran it, a feature inventory is complete, or a production credential is absent elsewhere. It does not deploy and cannot police other tools.

Use trusted reporters and protected CI to obtain authenticated executor/reviewer/human identity and artifact provenance outside the builder's write authority. Protect acceptance and inventory changes with independent code-owner review. Pin the gate itself to a reviewed revision rather than trusting a pull request's modified gate to certify itself. Require all platform lanes and the aggregate through repository protection. Restrict production credentials to separately approved deployment jobs. Test those controls with unauthorized/missing/stale evidence, not just a happy path.

## Retention and privacy

Keep small public-safe native reports, terminal `.cast` recordings, summaries, artifact digests and findings in the change dossier. Large screenshots/videos/traces may live in approved immutable artifact storage; retain a durable public-safe index, digest, access and retention terms. Never rely exclusively on expiring CI links. For the bundled local gate, materialize approved artifacts inside the evidence directory before validation; v1 rejects remote URLs and escaping paths. Downloading them requires existing access and permission, not embedded credentials.

Redact at capture where possible: use synthetic users, test accounts and non-sensitive fixture data. Review recordings and logs before public release. A redacted derivative has a new digest and retains a private provenance link when policy permits. Avoid secrets in command arguments. The recording helper captures actual command stdout/stderr, not a security-filtered channel.

## Expected failure controls

Demonstrate rejection of at least: removed feature/check mapping, required optionalization, author-as-verifier or shared author context, missing second harness, stale source/plan/recipe/environment, missing recording/effect/cleanup, zero native checks, missing learned-check sensitivity, unresolved finding, missing outside review/final verifier, escaping artifact path, and unapproved/stale production action. The gate's tests cover these declared metadata invariants. Real product and CI trust-boundary sensitivity are separate qualification duties.
