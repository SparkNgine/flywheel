# Flywheel required checks

Last updated: 2026-12-05

Every row is required by the complete verification recipe. Checkboxes are an inventory, not self-attested passes. Link any new learned regression to an executable failing detector and the accepted machine plan.

- [ ] CHECK-CONSUMER: Drive real init/help/version/snapshot/gate/recording commands against owned isolated repositories and independently inspect resulting files/exits; no global changes.
- [ ] CHECK-INVENTORY: Reject missing/optionalized feature or learned-check mappings, empty/duplicate inventories and zero-run/native failures. Automated: `tests/test_gate.py`.
- [ ] CHECK-INDEPENDENCE: Reject author IDs, shared author contexts, unavailable capability, missing peer/cross harness, missing outside review or distinct final verdict. Automated: `tests/test_gate.py`.
- [ ] CHECK-FRESHNESS: Reject stale source/plan/recipe/environment, missing/tampered/escaping artifacts and absent action/native/effect/recording/cleanup evidence. Automated: `tests/test_gate.py`.
- [ ] CHECK-APPROVAL: Reject missing/stale/non-human production approval, changed artifact/receipt/environment/action scopes and unsandboxed payment plans. Automated: `tests/test_gate.py`.
- [ ] CHECK-REGRESSION: Preserve all failures/retries; new decisive guards demonstrate intended-bad rejection and corrected-state pass. Required self-test count cannot be zero. Automated: `scripts/run_checks.py`.
- [ ] CHECK-PUBLICATION: Authored docs contain no private paths/credential patterns, local links resolve, source hashes/licenses remain intact, and no production/global installation claims are invented. Automated integrity checks plus independent substantive review: `scripts/check_repository.py`.

- [ ] LEARN-INVENTORY-FORMAT: A malformed feature/check checkbox must fail, not disappear from coverage. Guard: `inventory()` rejects unparsed rows. Regression: `test_malformed_inventory_row_cannot_silently_drop_required_coverage`; required CI: `scripts/run_checks.py`. Known-bad/control observations belong in the change dossier.
- [ ] LEARN-GIT-PATH: An in-repo symlink into `.git` must not bypass the initializer's git-internal boundary. Guard: resolved-path check in `local_path()`. Regression: `test_init_does_not_follow_symlink_into_git_internals`; required CI: `scripts/run_checks.py`.
- [ ] LEARN-DANGLING-SYMLINK: A dangling source symlink must not be treated as a tracked deletion or hide changes to its target. Guard: symlink rejection precedes existence/deletion handling in `snapshot()`. Regression: `test_dangling_source_symlinks_are_not_silent_tracked_deletions`; required CI: `scripts/run_checks.py`. Discovered by independent peer verification.
- [ ] LEARN-EVIDENCE-PRIVACY: Native `.txt` logs and `.cast` recordings must be included in the public-evidence privacy detector, not only Markdown/code/JSON. Guard: `scripts/check_repository.py` scans supported textual evidence formats. Regression: `test_privacy_check_covers_native_logs_and_terminal_recordings`, with synthetic sensitive-path rejection and sanitized controls; required CI: `scripts/run_checks.py` and repository checker.
- [ ] LEARN-TASK-LIST-SYNTAX: Any Markdown task-list item (`*`/`+`/ordered markers, indentation, extra spacing or blockquotes) must count as an inventory row and fail if malformed, not silently drop out of required coverage. Guard: `INVENTORY_ROW` in `inventory()`. Regression: `test_alternate_task_list_syntax_cannot_silently_drop_required_coverage`; required CI: `scripts/run_checks.py`. Found by outside review of `20261205.00`.
- [ ] LEARN-HARNESS-CASE: Harness names that differ only by case or surrounding whitespace must not satisfy the cross-harness rule or bypass the Claude-requires-Codex rule. Guard: `harness()` normalization in `validate()`. Regressions: `test_harness_names_are_case_insensitive_for_independence_rules`, `test_claude_authored_work_requires_codex_regardless_of_case`; required CI: `scripts/run_checks.py`. Found by outside review of `20261205.00`.

No past feedback regressions were imported from private repositories. The first two learned checks arose from author review; the symlink and evidence-privacy gaps were independently verified. Retain known-bad proof and independent rechecks in the candidate dossier. Narrow path/credential detectors do not replace substantive privacy review.
