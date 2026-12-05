# 20261205.01: Close gate fail-open paths in inventories and harness identity

Last updated: 2026-12-05

## Decision state

**Candidate 3 (`93a8d10`, source SHA-256 `7a9f7966cf7ebc9bfeaa096ff2205c06da0b3a5cdd2b85c548887558001e83d5`): independent Claude PASS and independent Codex PASS.** Both non-author seats confirmed the observed revision and source hash, 46/46 native tests, the full accepted scope, and that every blocking finding from candidates 1 (`f8c8d15`) and 2 (`3078991`) is fixed. Builder: `builder`, harness `claude`. Seats: `claude-003` (claude) and `codex-004` (codex).

**Not verified-READY.** This record has no machine `plan.json`/`receipt.json`, so the Flywheel gate has not been run against it. The verifier reports are retained as evidence instead. The non-blocking findings below are still open, and merge and release need separate human authority.

## Scope

1. **Inventory coverage (gate integrity).** Every checkbox a Markdown renderer can draw in a feature/check inventory must belong to exactly one valid `FEAT-/CHECK-/LEARN-` row, or the gate blocks. Nothing may silently drop out of required coverage.
2. **Harness identity (independence).** Author and executor harnesses resolve to exactly one of `claude`, `codex`, `gemini` or `grok` after case-folding, trimming, separator normalization and aliases (`claude-code`, `codex-cli`, `openai-codex`, `gemini-cli`, `grok-cli`). Unknown names are rejected. Two spellings of one harness cannot satisfy the two-harness rule, and a Claude author in any spelling still needs Codex verification.

Non-goals: authenticating actors, the HEAD-equality design, and the other should-do review items.

## History (retained, not relabeled)

| Step | Candidate | Result | Record |
| --- | --- | --- | --- |
| Outside review of `main` | `cdfeba2` | Found `- [ ]`-only row parsing and case-sensitive harness names | PR description |
| Builder fix 1 | `4a99e1e` | Alternate markers, case-folding. Not independently verified | Git history |
| Builder fix 2 | `f8c8d15` | Stacked nested markers, stray-checkbox check, harness aliases and allowlist; 42/42 tests | Git history |
| Claude verifier `claude-001` | `f8c8d15` | **FAIL**: V-01 `splitlines()` splits on form feed/U+2028 so `- [\f]` rows vanish (regression from base); V-02 a box on the line after a blank list item, or a whitespace box, is not detected; V-03 tests miss both; V-04 this record was stale. 42/42 native, 152 CLI runs | [report](verification/runs/claude-001/verification-report.json) |
| Codex verifier `codex-001` | `f8c8d15` | **BLOCKED**: installed Codex CLI 0.137.0 too old for the account's model. CLI upgraded to 0.174.0 with the owner's approval | [error](verification/runs/codex-001/blocked.txt) |
| Codex verifier `codex-002` | `f8c8d15` | **FAIL**: F1 a second checkbox later on a valid row's line (plain, `<li>`, `<br>`) is ignored; F2 this record was stale; F3 the shared recipe hard-coded a Codex builder. 42/42 native, 101 CLI runs | [report](verification/runs/codex-002/verification-report.json) |
| Builder fix 3 (candidate 2) | `3078991` | Root cause: checkbox detection was per-line, skipped lines that held a valid row, knew only a literal space or x/X box, and split lines on non-Markdown separators. Now inventory text splits only on Markdown line endings, a leading BOM is ignored, an HTML checkbox input blocks, and every checkbox-like token in the whole file (a bracketed x/X or Unicode whitespace character) must be the box of exactly one valid row. Recipe and docs updated | This change |
| Claude verifier `claude-002` | `3078991` | **FAIL**: V-01, V-02, F1 and the doc drift are fixed. New: N-01 HTML checkbox inputs with a quoted `>` before `type` or a character reference in `checkbox` bypass the regex (blocking); N-02 the same regex is quadratic on repeated unterminated `<input` (16 s for 224 KB); N-03 fail-closed false positives (inline-code box, `[x]` link text) plus non-ASCII digits accepted as ordered markers. 44/44 native, 240 CLI runs | [report](verification/runs/claude-002/verification-report.json) |
| Codex verifier `codex-003` | `3078991` | **FAIL**: prior findings fixed. New: F1 the same HTML attribute bypasses, including a hex character reference (blocking); F2 the same quadratic scan. 44/44 native, 269 CLI runs | [report](verification/runs/codex-003/verification-report.json) |
| Builder fix 4 (candidate 3) | see PR | HTML attributes are no longer parsed: any HTML `input` element in an inventory fails outright (linear-time search). Ordered markers accept ASCII digits only. N-03's inline-code and link-text false positives are kept as documented fail-closed behavior | This change |
| Claude verifier `claude-003` | `93a8d10` | **PASS**: prior N-01, N-02 and N-03 are fixed, and V-01, V-02 and F1 are still fixed. 46/46 native, 242 CLI runs, no bypass found. Non-blocking: C3-01 quadratic time on large valid inventories; C3-02 a list item that starts with a link is rejected as a malformed row; C3-03 a description wrapped onto the next line is now rejected | [report](verification/runs/claude-003/verification-report.json) |
| Codex verifier `codex-004` | `93a8d10` | **PASS**: prior findings fixed. 46/46 native, 361 CLI runs, 0 mismatches. Non-blocking: C3-P1, the same quadratic time as C3-01; C3-H1 its own stale-environment probe was set up wrong, corrected with both attempts retained | [report](verification/runs/codex-004/verification-report.json) |

## Author-observed results for candidate 3

- Known-bad: the new cases (four HTML attribute variants, an uppercase input tag split across lines, a non-ASCII digit marker, and 50,000 repeated unterminated `<input`) failed against `3078991`: 6 failures, and the suite took 46 s.
- Corrected: 46/46 native tests with 0 skips in about 6 s; `check_repository.py` passes. The four maintained inventories parse to the same IDs as base.

These are builder checks, not independent verification.

## Open non-blocking findings on candidate 3

| ID | Finding | Disposition |
| --- | --- | --- |
| C3-01 / C3-P1 | The error message's f-string calls `line_of()` for every box even when the check passes, so time grows quadratically with valid rows (about 7 s at 32,000-40,000 rows, 14.5 s at 60,000; base takes 0.1 s). Fails safe: no bypass | Open. A fix needs a new candidate and fresh independent verification |
| C3-02 | A list item whose text starts with a Markdown link (a dash or number, then bracketed link text, then a parenthesized target) counts as a row and is rejected as malformed. Base rejected only the top-level dash form. Fails safe, but wrongly blocks legitimate inventories | Open, same condition |
| C3-03 | A row whose description wraps onto the next line is rejected. Base accepted it only because its pattern could cross the newline | Open. Keeping descriptions on the ID's line may stay the documented rule |
