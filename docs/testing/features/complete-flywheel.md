# Complete Flywheel verification recipe

Last updated: 2026-12-05

## Scope and eligibility

Cover every `FEAT-...` and `CHECK-...`/`LEARN-...` row in the maintained inventories. Requires Python 3.11+, git, an isolated temporary directory and a non-author fresh context. Take the builder harness and required seats from the accepted work packet/plan, not from this recipe: at least one independent non-author on the builder's own harness plus one on a different supported harness (`claude`, `codex`, `gemini` or `grok`), and a Codex seat whenever the builder used Claude. No Apple/GPU/browser application is part of this repository, so no imaginary device run is claimed.

Read `AGENTS.md`, `ENGINEERING_OVERLORD.md`, the combined skill and the exact accepted work packet/plan. Verify source snapshot, native tool versions, allowed effects and evidence destination. A verifier may write only owned fixtures and assigned dossier evidence; product fixes go back to the builder.

## Launch and Doctor

From the repository root, run `python3 --version`, `git status --short --branch`, `python3 scripts/flywheel.py --help`, and `python3 scripts/flywheel.py snapshot`. Check the actual observed candidate against the accepted plan, not the builder's completion narrative. There is no server to start; launch means running the actual CLI per isolated fixture.

## Drive all public features

1. Run `python3 scripts/run_checks.py --report <assigned-run-dir>/quality.json` and `python3 scripts/check_repository.py`; retain stdout/stderr, real counts and exit status. Tests deliberately use synthetic record fixtures to challenge metadata validation, not to fake product observations.
2. Independently create an owned empty git repository, put an unrelated sentinel file in it, and invoke the actual `init --repo`. Inspect all four written files and the sentinel. Repeat init and introduce a preexisting inventory in another owned fixture: both must reject without changing existing bytes or writing partial files. Load the copied policy/skill from their actual consuming paths and assess whether they are self-contained and enforce the requested five-step role boundaries.
3. Run the real snapshot on an initialized committed fixture. Observe determinism, a changed nonignored file changing the hash, an ignored file not changing it, and a dossier evidence addition not introducing a circular source hash. Deletions and mode changes remain source changes.
4. Use an explicitly synthetic minimal metadata fixture to invoke the **actual gate CLI**. Establish a valid metadata record passes, then mutate one prerequisite at a time: missing second harness, author identity/context, omitted feature/check, zero count, stale candidate/plan/recipe/environment, missing/tampered/escaping evidence, no sensitivity, missing review/final verdict, unresolved finding, missing/stale production approval, harness spelling/alias/unknown-name variants, and inventory checkboxes the parser must not drop (alternate or stacked list markers, whitespace or line-break boxes, a box on the next line or later on a valid row's line, HTML checkboxes). The gate must exit nonzero for the intended invariant, not a setup error. These fixture metadata passes are not independent consumer-product execution claims.
5. Run the recording helper against a real help command and an intentionally nonzero command. Verify actual output events and process exit propagation. Reusing an output path must fail without overwriting the first recording. Inspect the actual `.cast` output, not a generated screenshot pretending to be a terminal.
6. Review complete source/docs and the source manifest/license boundaries for product fitness, architecture, quality, coverage, gate integrity and security/privacy. Run the copied skill on this real verification assignment: return any product bug without editing product code, and identify unavailable actions honestly. Assess CI/adapters as templates, not configured platform integrations.

## Evidence and sensitivity

Record actual command output using `python3 scripts/record_terminal.py --output <new-recording.cast> -- <actual-command>`. This is a noninteractive terminal output recording, not a desktop video. Save native quality JSON, commands/observations, independent file/effect readback, source hashes, findings and cleanup. New decisive checks require a known-bad failure for the intended cause and restored pass. Preserve all failed attempts in distinct run directories.

## Cleanup and handoff

Clean only the fixture resources you created. Use temporary-directory lifecycle controls; no server/global process was started. Verify dossier reports and recordings remain after cleanup. Return exact candidate/plan/recipe/config/fixture identities, actual actor/harness/context qualification, full inventory covered, native counts, limitations, source-review findings, and a separate final-verification verdict. Report any missing cross-harness or remote requirement as blocked, not self-certified. READY is not push or deployment authority.
