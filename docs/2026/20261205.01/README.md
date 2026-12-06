# 20261205.01: Close gate fail-open paths in inventories and harness identity

Last updated: 2026-12-05

## Decision state

**Candidate 10: further independent rounds WAIVED by the owner; candidate 10 is not independently verified.** The owner decided that this framework repository does not need exhaustive multi-round verification of its own gate: the framework exists to bring that rigor to other projects. The two requested fixes (the nested-checkbox coverage bypass and harness-alias canonicalization) passed both seats in candidate 3, and no verifier has found a defect in them since; every later failure was an edge case in the newer wrapped-description and would-be-row typo checks. Candidate 10's author-observed results are below. Candidate 9 (`65cdba4`) **failed** both seats on the same tab-indentation defect: a tab covering nested list indents, or one partly consumed by `>`, hid a next-line would-be row. Candidate 8 (`f5dbc73`) passed Codex and **failed** Claude: a list item whose content starts on the line after its marker escaped the would-be-row check. Candidate 7 (`fcb2509`) **failed** both seats: further invalid or malformed link shapes still exempted a would-be row, so the partial link parser was removed. Candidate 6 (`71fe62f`) passed Claude with non-blocking findings and **failed** Codex: a bracketed label followed only by an opening parenthesis (an incomplete link) hid a would-be row. Candidate 5 (`61ae48c`) **failed** both seats on the same blocking defect: a continuation line holding only Unicode whitespace was accepted as a description. Candidate 4 (`91b7724`) failed Codex. Candidate 3 (`93a8d10`) passed both seats; its non-blocking findings were fixed afterwards at the owner's request. Candidates 1 (`f8c8d15`) and 2 (`3078991`) failed. Passes never carry over to a new candidate. Builder: `builder`, harness `claude`. Required seats: an independent non-author `claude` verifier and a `codex` verifier.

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
| Builder fix 7 (candidate 6) | `71fe62f` | Blankness uses `str.isspace()`, so any Unicode whitespace is blank. Would-be rows are any list item starting with `[` unless it starts with an inline or full/collapsed reference link, whose text may contain backslash escapes; this also catches an unclosed `[WIP` typo. U+FEFF is a box character. A tab right after `>` is documented as fail-closed | Git history |
| Claude verifier `claude-006` | `71fe62f` | **PASS** with non-blocking findings: every round-5 finding fixed, no coverage bypass and no super-linear input found. V6C-01 a description after a no-break or ideographic space on the ID's line was rejected (regression from base); V6C-02 a wrapped continuation that renders no description (`---`, `***`, `#`, a lone U+FEFF, or a column-0 `>` that opens a new blockquote under `- > -`) passed. 52/52 native, 214 CLI runs | [report](verification/runs/claude-006/verification-report.json) |
| Codex verifier `codex-007` | `71fe62f` | **FAIL**: C6-CX-01 a link label followed only by `(` or `[`, with no closing delimiter, was treated as a link, so a malformed would-be row (a `TODO` label, a lone opening parenthesis, then a `FEAT-HIDDEN` ID) was skipped and the gate passed (blocking; regression from base; no canonical box bypassed). C6-CX-H01 was the verifier's own fixture mistake, corrected and retained. 52/52 native, 480 CLI runs | [report](verification/runs/codex-007/verification-report.json) |
| Builder fix 8 (candidate 7) | `fcb2509` | C6-CX-01: a list item is exempt only if it starts with a complete link, checked by a linear procedural parser: a destination (`<…>`, or text without spaces whose parentheses balance), an optional title, then `)`, or a complete reference label. V6C-01: a same-line description may follow any Unicode space but must hold a visible character. V6C-02: a wrapped line must re-enter every container of the row (each `>`, each list item's full indent with tab stops of 4) and then start with ordinary text, not a new block | Git history |
| Claude verifier `claude-007` | `fcb2509` | **FAIL**: C6-CX-01's reported shapes, V6C-01 and V6C-02 fixed. New: V7C-01 an angle destination closed only by an escaped `>` exempted a would-be row (blocking); V7C-02 link text containing a link or code span exempted a would-be row (blocking); V7C-03 an undefined collapsed reference exempted one; V7C-04 a valid escaped-angle link rejected; V7C-05 descriptions of Hangul fillers, the blank braille cell or a combining mark passed; V7C-06 dead `quote_prefix()`. 55/55 native, 432 CLI runs | [report](verification/runs/claude-007/verification-report.json) |
| Codex verifier `codex-008` | `fcb2509` | **FAIL**: C7-CX-01 an escaped space, control character or unclosed escaped angle in a destination exempted a would-be row (blocking); C7-CX-02 a malformed label or reference target did the same (blocking); C7-CX-03 valid escaped-angle and title-only links rejected; C7-CX-H01 the verifier's own setup mistakes, corrected and retained. 55/55 native, 571 gate runs | [report](verification/runs/codex-008/verification-report.json) |
| Builder fix 9 (candidate 8) | `f5dbc73` | Root cause: three rounds found gaps in a partial CommonMark link parser that decided which `[`-led items to skip. It is removed. A `[`-led list item that names `FEAT-`, `CHECK-` or `LEARN-` on its line must be a valid row; an item naming no ID cannot be an inventory entry, so link-led prose in any form is left alone, and rendered boxes stay covered by whole-file checkbox accounting. Descriptions need a letter or digit that renders (V7C-05). Dead code removed (V7C-06) | Git history |
| Codex verifier `codex-009` | `f5dbc73` | **PASS**: every round-7 finding fixed, no product defect found. C8-CX-H01 and C8-CX-H02 were the verifier's own expectation mistakes (a chain ending in `>`, a tab partly consumed by `>`), corrected and retained. 55/55 native, 672 CLI runs | [report](verification/runs/codex-009/verification-report.json) |
| Claude verifier `claude-008` | `f5dbc73` | **FAIL**: every round-7 finding fixed. New: V8C-01 a list item that starts with a blank line (`-`, then an indented `[TODO] FEAT-HIDDEN: …`) was not checked as a would-be row (blocking; not a regression from base). Non-blocking: V8C-02 escaped or entity-encoded spellings (`FEAT\-X`, `FEAT&#45;X`, `\[]`) passed; V8C-03 a regex ran twice per line, an unreachable harness branch, and a very long docs paragraph. 55/55 native, 512 CLI runs | [report](verification/runs/claude-008/verification-report.json) |
| Builder fix 10 (candidate 9) | `65cdba4` | V8C-01: an item that starts with a blank line takes its first content from the next line once it re-enters the item's containers, and that content gets the same would-be-row check. V8C-02: the check accepts an escaped `\[` and matches `FEAT`, `CHECK` or `LEARN` not followed by a letter or digit. V8C-03: one row match per line, and the inventory rules in `docs/evidence.md` are split into a list. The harness type check is kept as defense in depth | Git history |
| Codex verifier `codex-010` | `65cdba4` | **FAIL**: every round-8 finding fixed. C9-CX-01 one tab spanning two nested list indents hid a next-line would-be row (`- -`, then a tab and `[TODO] FEAT-HIDDEN: …`) (blocking); C9-CX-02 the same defect rejected a valid tab-indented wrapped description. 56/56 native, 598 CLI runs | [report](verification/runs/codex-010/verification-report.json) |
| Claude verifier `claude-009` | `65cdba4` | **FAIL**: every round-8 finding fixed. V9C-01 the same tab defect, including a tab partly consumed by `>` (`> -`, then `>`, a tab and `[TODO] FEAT-HIDDEN: …`) (blocking); V9C-02 the same false rejection; V9C-03 entity-encoded `[`, entity letters, comment-split or lookalike ID prefixes are not detected. 56/56 native, 481 CLI runs | [report](verification/runs/claude-009/verification-report.json) |
| Builder fix 11 (candidate 10) | see PR | Root cause: the container walk measured each list indent from where the previous tab ended, not from where the previous indent ended, and consumed a whole tab after `>`. Rows and continuations now share one scanner: each indent is measured from the previous content column, so a tab's overshoot counts toward the next nested item, and `>` consumes one column of a following tab, leaving the rest as indentation. Literal ID matching is documented (V9C-03); `INVENTORY_ROW` renamed `WOULD_BE_ROW` | `985c473` |
| Owner decision | see PR | Further independent rounds waived: the framework repository does not need exhaustive multi-round verification of its own gate. Candidate 10 stays author-checked only | This change |

## Author-observed results for candidate 10

- Known-bad: against candidate 9, the tab-indented next-line would-be rows (7) fail and the tab-indented wrapped descriptions (5) error: 7 failures, 5 errors.
- Corrected: 56/56 native tests with 0 skips; `check_repository.py` passes. The four maintained inventories parse to the same IDs as base. 100,000 tabbed quote levels take 0.11 s, 60,000 tabbed wrapped rows 0.23 s, and 300,000-tab runs 0.07 s.

These are builder checks, not independent verification.

## Author-observed results for candidate 9

- Known-bad: against candidate 8, the next-line item cases (7) and the escaped or entity spellings (3) fail: 10 failures.
- Corrected: 56/56 native tests with 0 skips; `check_repository.py` passes. The four maintained inventories parse to the same IDs as base. 100,000 stacked markers or quotes, 200,000-space marker runs and 50,000 empty items each take under 0.1 s.

These are builder checks, not independent verification.

## Author-observed results for candidate 8

- Known-bad: against candidate 7, the round-7 would-be rows (9), the blank-rendering descriptions (4) and the link-led prose now accepted (1 error) fail: 13 failures, 1 error.
- Corrected: 55/55 native tests with 0 skips; `check_repository.py` passes. The four maintained inventories parse to the same IDs as base. 100,000 link items parse in 0.08 s, 80,000 wrapped quoted rows in 0.26 s, and a 500,000-character blank description is rejected in 0.02 s.

These are builder checks, not independent verification.

## Author-observed results for candidate 7

- Known-bad: against candidate 6, the new incomplete-link rows (7), pathological link targets (5), invisible same-line descriptions (2), non-description and container-leaving continuations (13) fail, and the Unicode-space same-line descriptions error (3): 27 failures, 3 errors.
- Corrected: 55/55 native tests with 0 skips in about 9 s; `check_repository.py` passes. The four maintained inventories parse to the same IDs as base. Pathological inputs stay linear: 100,000-character link targets made of spaces, `(`, `<` or backslashes are rejected in milliseconds; 80,000 wrapped quoted rows parse in 0.25 s; 100,000-deep nested markers or quotes take under 0.1 s.

These are builder checks, not independent verification.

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
| V5C-01 / C5-CX-01 | Unicode-whitespace-only continuation accepted as a description | Fixed in candidate 6; confirmed by `claude-006` and `codex-007` |
| C5-CX-02 | A link with an escaped closing bracket rejected as a malformed row | Fixed in candidate 6; confirmed by `claude-006` and `codex-007` |
| V5C-02 | A U+FEFF box later on a row's line not counted | Fixed in candidate 6 (U+FEFF is a box character) |
| V5C-03 | A tab straight after `>` counts as unindented under CommonMark tab stops | Kept fail-closed and documented; no coverage loss |

## Findings on candidate 6

| ID | Finding | Disposition |
| --- | --- | --- |
| C6-CX-01 | A link label followed only by `(` or `[` exempted a malformed would-be row (blocking) | Reported shapes fixed in candidate 7 (confirmed by both seats); the class was closed in candidate 8 by removing the link exemption |
| V6C-01 | A same-line description after a no-break or ideographic space rejected | Fixed in candidate 7; confirmed by `claude-007` |
| V6C-02 | Wrapped continuations that render no description, or leave the row's containers, accepted | Fixed in candidate 7; confirmed by `claude-007` |
| C6-CX-H01 | Verifier fixture mistake (an extra unescaped bracket), corrected by the verifier | No product change; retained in `codex-007` |
| Not findings (`claude-006`) | Link text that holds a code span with `]` or wraps across lines is rejected; rows inside code blocks or HTML comments are counted; ballot-box glyphs are plain text | Kept fail-closed (over-counting cannot drop coverage) |

## Findings on candidate 7

| ID | Finding | Disposition |
| --- | --- | --- |
| C7-CX-01 / V7C-01 | Invalid inline link targets exempted a would-be row (blocking) | Fixed in candidate 8: any `[`-led item naming an ID must be a valid row, whatever its link syntax |
| C7-CX-02 / V7C-02 | Malformed labels, or links and code spans inside link text, exempted a would-be row (blocking) | Fixed in candidate 8, same rule |
| V7C-03 | An undefined collapsed reference exempted a would-be row | Fixed in candidate 8, same rule |
| C7-CX-03 / V7C-04 | Valid escaped-angle and title-only links rejected | Fixed in candidate 8: link-led items naming no ID are accepted in any form |
| V7C-05 | Descriptions of Hangul fillers, the blank braille cell or a combining mark passed | Fixed in candidate 8: a description needs a letter or digit that renders. Descriptions that are only an HTML comment or an empty link are documented as out of scope (the gate does not render Markdown) |
| V7C-06 | Dead `quote_prefix()` | Removed in candidate 8 |
| C7-CX-H01 / V7C-H01 | Verifier setup and expectation mistakes, corrected by the verifiers | No product change; retained in the reports |

## Findings on candidate 8

| ID | Finding | Disposition |
| --- | --- | --- |
| V8C-01 | A list item starting with a blank line hid a would-be row on its next line (blocking) | Fixed in candidate 9 for space indentation (confirmed by both seats); tab indentation fixed in candidate 10 (not independently verified; rounds waived) |
| V8C-02 | Escaped or entity-encoded ID hyphens and an escaped opening bracket passed | Fixed in candidate 9; confirmed by `claude-009` |
| V8C-03 | Double row match per line; unreachable non-string harness branch; long docs paragraph | Match and docs fixed in candidate 9. The harness type check stays as defense in depth if a caller skips `nonempty()` |
| C8-CX-H01 / C8-CX-H02 | Verifier expectation mistakes, corrected by the verifier | No product change. A continuation relying on a tab partly consumed by `>` stays fail-closed, now documented |

## Findings on candidate 9

| ID | Finding | Disposition |
| --- | --- | --- |
| C9-CX-01 / V9C-01 | A tab spanning nested list indents, or partly consumed by `>`, hid a next-line would-be row (blocking) | Fixed in candidate 10; not independently verified (rounds waived) |
| C9-CX-02 / V9C-02 | The same defect rejected valid tab-indented wrapped descriptions | Fixed in candidate 10; not independently verified (rounds waived) |
| V9C-03 | Entity-encoded `[`, entity letters, comment-split or lookalike ID prefixes not detected | Documented as literal matching in `docs/evidence.md`; deliberate spellings, not typos, and no rendered box is lost |
