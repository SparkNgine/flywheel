# 20261205.01: Close gate fail-open paths in inventories and harness identity

Last updated: 2026-12-05

## Decision state

**Candidate 6: independent Claude and Codex verification PENDING.** Candidate 5 (`61ae48c`) **failed** both seats on the same blocking defect: a continuation line holding only Unicode whitespace was accepted as a description. Candidate 4 (`91b7724`) failed Codex. Candidate 3 (`93a8d10`) passed both seats; its non-blocking findings were fixed afterwards at the owner's request. Candidates 1 (`f8c8d15`) and 2 (`3078991`) failed. Passes never carry over to a new candidate. Builder: `builder`, harness `claude`. Required seats: an independent non-author `claude` verifier and a `codex` verifier.

**Not verified-READY.** This record has no machine `plan.json`/`receipt.json`, so the Flywheel gate has not been run against it. The verifier reports are kept as evidence instead. Merge and release need separate human authority.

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
| Builder fix 5 (candidate 4) | `91b7724` | C3-01: the failure message is built only when a box is out of place, so valid inventories are linear-time. C3-02: a list item that starts with an inline or reference link is no longer a would-be row; other bracketed starts such as `[TODO]` and `[]` remain malformed. C3-03: an empty description may wrap onto the next line if it is indented, at the same blockquote depth, and not a list item | This change |
| Claude verifier `claude-004` | `91b7724` | **PASS** with non-blocking findings: C3-01, C3-02 and C3-03 fixed, no earlier bypass reopened. V4-N1 quadratic continuation regex on a whitespace-only line (6.4 s at 50,000 spaces); V4-N2 `  >Quoted` and an empty nested `> >` accepted as descriptions; V4-N3 GitLab `[~]` boxes off a row line not counted; V4-N4 shortcut-reference and nested-bracket link items rejected (as on base). 50/50 native, 220 CLI runs | [report](verification/runs/claude-004/verification-report.json) |
| Codex verifier `codex-005` | `91b7724` | **FAIL**: C4-CX-01 a misquoted or unindented continuation (`  >Description.`, `> Description.` under `> -`, a depth change) passed as a description (blocking under the accepted rule; no coverage loss); C4-CX-02 a correct continuation under spaced quote markers (`>  >`) was rejected; C4-CX-03 the same quadratic whitespace backtracking (10 s at 64 KB). Earlier fixes held. 50/50 native, 575 CLI runs | [report](verification/runs/codex-005/verification-report.json) |
| Builder fix 6 (candidate 5) | `61ae48c` | Root cause: a backtracking regex was parsing blockquote structure. Replaced with a procedural `quote_prefix()` parser: each `>` consumes one optional space, and the remainder must be indented, non-blank, at the row's quote depth and not a list item. Linear time. Added GitLab `~` to recognized box characters. Documented that shortcut-reference and nested-bracket link items, and app-specific statuses such as Obsidian `[/]`, stay fail-closed | This change |
| Claude verifier `claude-005` | `61ae48c` | **FAIL**: V5C-01 a continuation of indentation plus only Unicode whitespace (no-break space, form feed, U+3000, U+2028) passed as a description (blocking; regression from base; no coverage loss). Non-blocking: V5C-02 a U+FEFF box later on a row's line was not counted; V5C-03 a tab right after `>` counts as unindented (fail-closed). Every round-4 finding fixed. 51/51 native, 256 CLI runs | [report](verification/runs/claude-005/verification-report.json) |
| Codex verifier `codex-006` | `61ae48c` | **FAIL**: C5-CX-01, the same Unicode-whitespace continuation (blocking). Non-blocking: C5-CX-02 a link with an escaped closing bracket (`* [Spec \]]` followed by a link target) was rejected as malformed. Every round-4 finding fixed. 51/51 native, 449 CLI runs | [report](verification/runs/codex-006/verification-report.json) |
| Builder fix 7 (candidate 6) | see PR | Blankness uses `str.isspace()`, so any Unicode whitespace is blank. Would-be rows are any list item starting with `[` unless it starts with an inline or full/collapsed reference link, whose text may contain backslash escapes; this also catches an unclosed `[WIP` typo. U+FEFF is a box character. A tab right after `>` is documented as fail-closed | This change |

## Author-observed results for candidate 6

- Known-bad: against candidate 5, the new Unicode-whitespace continuation cases (4), the escaped-bracket link items, the unclosed-bracket typo and the hidden U+FEFF box failed (6 failures, 1 error).
- Corrected: 52/52 native tests with 0 skips in about 8 s; `check_repository.py` passes. The four maintained inventories parse to the same IDs as base. Pathological inputs stay linear: 200,000 backslashes or escaped brackets, 100,000 stacked markers, and a 64,000-character Unicode-whitespace continuation each take milliseconds; 60,000 rows plus 60,000 link items parse in 0.11 s.

These are builder checks, not independent verification.

## Non-blocking findings on candidate 3

| ID | Finding | Disposition |
| --- | --- | --- |
| C3-01 / C3-P1 | The error message's f-string calls `line_of()` for every box even when the check passes, so time grows quadratically with valid rows (about 7 s at 32,000-40,000 rows, 14.5 s at 60,000; base takes 0.1 s). Fails safe: no bypass | Fixed in candidate 4, pending verification |
| C3-02 | A list item whose text starts with a Markdown link (a dash or number, then bracketed link text, then a parenthesized target) counts as a row and is rejected as malformed. Base rejected only the top-level dash form. Fails safe, but wrongly blocks legitimate inventories | Fixed in candidate 4, pending verification |
| C3-03 | A row whose description wraps onto the next line is rejected. Base accepted it only because its pattern could cross the newline | Fixed in candidate 4 (indented continuation at the same blockquote depth), pending verification |

## Findings on candidate 4

| ID | Finding | Disposition |
| --- | --- | --- |
| C4-CX-01 / V4-N2 | Misquoted, unindented or empty nested-quote continuations accepted as descriptions | Fixed in candidate 5, pending verification |
| C4-CX-02 | Continuation under spaced quote markers rejected | Fixed in candidate 5, pending verification |
| C4-CX-03 / V4-N1 | Quadratic continuation regex on whitespace-only lines | Fixed in candidate 5 (procedural parser), pending verification |
| V4-N3 | GitLab `[~]` boxes off a row line not counted | Fixed in candidate 5 (`~` is a box character). Obsidian-style custom statuses stay out of scope, documented |
| V4-N4 | Shortcut-reference and nested-bracket link items rejected as malformed (same as base) | Kept fail-closed and documented in `docs/evidence.md` |

## Findings on candidate 5

| ID | Finding | Disposition |
| --- | --- | --- |
| V5C-01 / C5-CX-01 | Unicode-whitespace-only continuation accepted as a description | Fixed in candidate 6, pending verification |
| C5-CX-02 | A link with an escaped closing bracket rejected as a malformed row | Fixed in candidate 6, pending verification |
| V5C-02 | A U+FEFF box later on a row's line not counted | Fixed in candidate 6 (U+FEFF is a box character) |
| V5C-03 | A tab straight after `>` counts as unindented under CommonMark tab stops | Kept fail-closed and documented; no coverage loss |
