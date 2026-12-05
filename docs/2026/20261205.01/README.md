# 20261205.01: Close two gate fail-open paths

Last updated: 2026-12-05

## Decision state

**Author preparation: PASS. Independent same-harness and cross-harness verification: NOT-RUN.** This change was authored with Claude Code. Under the contract it still needs a non-author Claude verifier, a Codex verifier, outside review and a distinct final verdict before it can be called verified-READY. No plan/receipt is recorded here because no independent run has happened; do not infer one.

## Findings fixed

1. **Inventory rows silently dropped (gate integrity).** `inventory()` only recognised `- [ ] ID: ...`. Rows written with other valid Markdown task-list syntax (`* [ ]`, `+ [ ]`, `1. [ ]`, nested/indented items, extra spacing, blockquotes) matched neither the ID pattern nor the malformed-row detector, so they vanished from required coverage and the gate could pass without mapping them. This reopened the failure class `LEARN-INVENTORY-FORMAT` was meant to close. Fix: any task-list item counts as a row; it must carry a valid ID and description or the gate fails. New learned check `LEARN-TASK-LIST-SYNTAX`.
2. **Harness names compared case-sensitively (independence).** An author on `codex` with executors recorded as `codex` and `Codex` passed the two-harness rule with one real harness. An author recorded as `Claude` skipped the Claude-requires-Codex rule. Fix: harness names are stripped and case-folded before comparison. New learned check `LEARN-HARNESS-CASE`. Aliases such as `claude-code` versus `claude` are not resolved; that needs a canonical harness registry and is left as a follow-up.

## Author-observed results

- Known-bad: the three new regression tests were written first and failed against the unchanged gate (nine failing subtests/tests, 38 run).
- Corrected: `python3 scripts/run_checks.py` reports 38 selected, 38 executed, 0 failures/errors/skips; `python3 scripts/check_repository.py` passes.
- The repository's own `docs/testing` inventories and the starter templates parse to the same ID sets as before.

These are builder checks, not independent verification.
