"""Independent-contract mutations of the evidence validator, not product proofs."""
import copy
import json
from pathlib import Path
import tempfile
import time
import unittest
from fixture import flywheel, setup_fixture, write_json


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.plan, self.receipt, self.plan_path, self.receipt_path = setup_fixture(self.repo)

    def validate(self):
        write_json(self.receipt_path, self.receipt)
        return flywheel.validate(self.repo, self.plan_path, self.receipt_path)

    def rejected(self, mutation, message):
        mutation()
        with self.assertRaisesRegex(flywheel.GateError, message):
            self.validate()

    def test_consistent_independent_records_are_accepted_as_metadata_only(self):
        result = self.validate()
        self.assertEqual((result["status"], result["required_scenarios"]), ("pass", 1))
        self.assertIn("metadata integrity only", result["scope"])

    def test_missing_cross_harness_cannot_pass(self):
        self.rejected(lambda: self.receipt["runs"].pop(), "cross-harness")

    def test_renamed_builder_context_is_not_independent(self):
        self.rejected(lambda: self.receipt["executors"][0].update(context_id="build-context"), "non-author context")

    def test_builder_identity_cannot_verify(self):
        self.rejected(lambda: self.receipt["executors"][0].update(id="builder"), "non-author")

    def test_zero_boolean_missing_or_failed_counts_cannot_pass(self):
        for value in (0, -1, True, None):
            with self.subTest(count=value):
                self.receipt["runs"][0]["test_count"] = value
                with self.assertRaisesRegex(flywheel.GateError, "executed checks"):
                    self.validate()

    def test_required_skip_or_block_never_becomes_green(self):
        for value in ("blocked", "fail", "not-run", "inconclusive", "skipped"):
            with self.subTest(verdict=value):
                self.receipt["runs"][0]["verdict"] = value
                with self.assertRaisesRegex(flywheel.GateError, "not passing"):
                    self.validate()

    def test_changed_source_invalidates_evidence(self):
        self.rejected(lambda: (self.repo / "source.txt").write_text("changed\n"), "source identity is stale")

    def test_untracked_source_participates_in_snapshot(self):
        self.rejected(lambda: (self.repo / "new-module.py").write_text("print('new')\n"), "source identity is stale")

    def test_deleted_tracked_source_participates_in_snapshot(self):
        self.rejected(lambda: (self.repo / "source.txt").unlink(), "source identity is stale")

    def test_changed_plan_is_not_prior_acceptance(self):
        changed = copy.deepcopy(self.plan)
        changed["scenarios"][0]["oracle"] = "weakened"
        write_json(self.plan_path, changed)
        with self.assertRaisesRegex(flywheel.GateError, "plan identity is stale"):
            self.validate()

    def test_dossier_additions_do_not_create_circular_source_hash(self):
        (self.plan_path.parent / "extra-evidence.txt").write_text("extra append-only evidence\n")
        self.assertEqual(self.validate()["status"], "pass")

    def test_all_artifact_kinds_are_required(self):
        original = copy.deepcopy(self.receipt)
        for kind in ("action-log", "native-report", "effect-readback", "cleanup", "recording"):
            with self.subTest(kind=kind):
                self.receipt = copy.deepcopy(original)
                self.receipt["runs"][0]["evidence"] = [r for r in self.receipt["runs"][0]["evidence"] if r["kind"] != kind]
                with self.assertRaisesRegex(flywheel.GateError, "missing"):
                    self.validate()

    def test_tampered_and_missing_artifacts_reject(self):
        path = self.repo / self.receipt["runs"][0]["evidence"][0]["path"]
        path.write_text("tampered\n")
        with self.assertRaisesRegex(flywheel.GateError, "digest mismatch"):
            self.validate()
        path.unlink()
        with self.assertRaisesRegex(flywheel.GateError, "missing artifact"):
            self.validate()

    def test_record_paths_cannot_escape(self):
        self.rejected(lambda: self.receipt["runs"][0]["evidence"][0].update(path="../outside.txt"), "inside repository")

    def test_record_symlinks_cannot_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "proof.txt"
            target.write_text("outside")
            link = self.plan_path.parent / "link.txt"
            link.symlink_to(target)
            self.receipt["runs"][0]["evidence"][0]["path"] = str(link.relative_to(self.repo))
            with self.assertRaisesRegex(flywheel.GateError, "symlink escapes"):
                self.validate()

    def test_learned_checks_require_known_bad_rejection(self):
        self.rejected(lambda: self.receipt["runs"][0]["sensitivity"].update(known_bad_rejected=False), "defect rejection")

    def test_stale_environment_or_recipe_reject(self):
        self.receipt["runs"][0]["environment"] = {"kind": "production"}
        with self.assertRaisesRegex(flywheel.GateError, "environment mismatch"):
            self.validate()
        self.receipt["runs"][0]["environment"] = self.plan["scenarios"][0]["environment"]
        self.receipt["runs"][0]["recipe_sha256"] = "0" * 64
        with self.assertRaisesRegex(flywheel.GateError, "stale recipe"):
            self.validate()

    def test_review_and_final_verification_are_distinct_required_records(self):
        original = copy.deepcopy(self.receipt)
        for duty in ("outside_review", "final_verification"):
            with self.subTest(duty=duty):
                self.receipt = copy.deepcopy(original)
                self.receipt.pop(duty)
                with self.assertRaisesRegex(flywheel.GateError, "non-author missing"):
                    self.validate()

    def test_unresolved_blocking_finding_rejects(self):
        self.rejected(lambda: self.receipt["findings"].append({"id": "BUG-1", "blocking": True, "disposition": "open"}), "unresolved blocking")

    def test_production_requires_separate_human_approval(self):
        self.validate()
        with self.assertRaisesRegex(flywheel.GateError, "human.*approval"):
            flywheel.validate(self.repo, self.plan_path, self.receipt_path, "production")

    def test_production_record_binds_exact_artifact_plan_receipt_environment_actions(self):
        self.validate()
        approval = {"actor_type": "human", "actor_id": "human-release-owner", "decision": "approve", "candidate": self.plan["candidate"], "plan_sha256": flywheel.digest(self.plan_path.read_bytes()), "receipt_sha256": flywheel.digest(self.receipt_path.read_bytes()), "environment": "production-eu", "one_way_doors": [], "approved_at": self.receipt["runs"][0]["finished_at"]}
        approval_path = self.plan_path.parent / "approval.json"
        write_json(approval_path, approval)
        self.assertEqual(flywheel.validate(self.repo, self.plan_path, self.receipt_path, "production", approval_path)["status"], "pass")
        for key, bad in (("actor_type", "agent"), ("actor_id", "peer"), ("candidate", {}), ("receipt_sha256", "0" * 64), ("environment", "other"), ("one_way_doors", [{"id": "new-action"}])):
            with self.subTest(key=key):
                changed = {**approval, key: bad}
                write_json(approval_path, changed)
                with self.assertRaises(flywheel.GateError):
                    flywheel.validate(self.repo, self.plan_path, self.receipt_path, "production", approval_path)

    def test_missing_feature_mapping_and_optionalization_reject(self):
        for field, bad in (("feature_ids", []), ("check_ids", []), ("required", False)):
            with self.subTest(field=field):
                changed = copy.deepcopy(self.plan)
                changed["scenarios"][0][field] = bad
                write_json(self.plan_path, changed)
                self.receipt["plan_sha256"] = flywheel.digest(self.plan_path.read_bytes())
                with self.assertRaisesRegex(flywheel.GateError, "entire feature/check inventory"):
                    self.validate()

    def test_duplicate_json_keys_are_rejected(self):
        self.receipt_path.write_text('{"schema_version":1,"schema_version":1}')
        with self.assertRaisesRegex(flywheel.GateError, "duplicate JSON key"):
            flywheel.validate(self.repo, self.plan_path, self.receipt_path)

    def test_malformed_inventory_row_cannot_silently_drop_required_coverage(self):
        path = self.repo / "features.md"
        path.write_text(path.read_text() + "- [ ] FEAT-lowercase: Previously ignored required behavior.\n")
        changed = copy.deepcopy(self.plan)
        changed["features"]["sha256"] = flywheel.digest(path.read_bytes())
        changed["candidate"].update(flywheel.snapshot(self.repo))
        write_json(self.plan_path, changed)
        self.receipt["candidate"] = changed["candidate"]
        self.receipt["plan_sha256"] = flywheel.digest(self.plan_path.read_bytes())
        for run in self.receipt["runs"]:
            run["candidate"] = changed["candidate"]
            run["plan_sha256"] = self.receipt["plan_sha256"]
        for duty in ("outside_review", "final_verification"):
            self.receipt[duty]["candidate"] = changed["candidate"]
            self.receipt[duty]["plan_sha256"] = self.receipt["plan_sha256"]
        with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
            self.validate()

    def rebind_inventory_change(self, path, text):
        path.write_text(text)
        changed = copy.deepcopy(self.plan)
        changed["features"]["sha256"] = flywheel.digest(path.read_bytes())
        changed["candidate"].update(flywheel.snapshot(self.repo))
        write_json(self.plan_path, changed)
        self.receipt["candidate"] = changed["candidate"]
        self.receipt["plan_sha256"] = flywheel.digest(self.plan_path.read_bytes())
        for run in self.receipt["runs"]:
            run["candidate"] = changed["candidate"]
            run["plan_sha256"] = self.receipt["plan_sha256"]
        for duty in ("outside_review", "final_verification"):
            self.receipt[duty]["candidate"] = changed["candidate"]
            self.receipt[duty]["plan_sha256"] = self.receipt["plan_sha256"]

    def test_alternate_task_list_syntax_cannot_silently_drop_required_coverage(self):
        path = self.repo / "features.md"
        original = path.read_text()
        for row in ("* [ ] FEAT-UNMAPPED: Star bullet.", "+ [ ] FEAT-UNMAPPED: Plus bullet.", "  - [ ] FEAT-UNMAPPED: Nested item.",
                    "1. [ ] FEAT-UNMAPPED: Ordered item.", "-  [ ] FEAT-UNMAPPED: Extra spacing.", "> - [ ] FEAT-UNMAPPED: Quoted item.",
                    "* [ ] FEAT-lowercase: Malformed star bullet.", "- - [ ] FEAT-UNMAPPED: Nested on one line.",
                    "* - [ ] FEAT-UNMAPPED: Mixed nested markers.", "- 1. [ ] FEAT-UNMAPPED: Ordered inside bullet.",
                    "1. - [ ] FEAT-UNMAPPED: Bullet inside ordered.", "- > - [ ] FEAT-UNMAPPED: Quote inside bullet.",
                    "-   - [ ] FEAT-UNMAPPED: Spaced nested markers.", "<li>[ ] FEAT-UNMAPPED: HTML list item.</li>",
                    "- [\f] FEAT-UNMAPPED: Form-feed box.", "* [\f] FEAT-UNMAPPED: Form-feed star box.",
                    "- [\u2028] FEAT-UNMAPPED: Line-separator box.", "- [\u00a0] FEAT-UNMAPPED: No-break-space box.",
                    "- [\n] FEAT-UNMAPPED: Newline box.", "-\n  [\t] FEAT-UNMAPPED: Box on the next line.",
                    "1.\n   [\u00a0] FEAT-UNMAPPED: Ordered box on the next line.", "> -\n>   [ ] FEAT-UNMAPPED: Quoted box on the next line.",
                    '<input type="checkbox"> FEAT-UNMAPPED: HTML checkbox input.',
                    '<input value=">" type="checkbox"> FEAT-UNMAPPED: Quoted greater-than before type.',
                    "<input title='a>b' type=checkbox checked> FEAT-UNMAPPED: Single-quoted greater-than.",
                    '<input type="&#99;heckbox"> FEAT-UNMAPPED: Decimal character reference.',
                    '<input type="&#x63;heckbox"> FEAT-UNMAPPED: Hex character reference.',
                    '<INPUT\nTYPE=CHECKBOX> FEAT-UNMAPPED: Uppercase tag across lines.',
                    "- [TODO] FEAT-UNMAPPED: Bracketed tag instead of a box.", "- [] FEAT-UNMAPPED: Empty box.",
                    "- [ ] FEAT-UNMAPPED:", "- [ ] FEAT-UNMAPPED:\nNot an indented continuation.",
                    "- [ ] FEAT-UNMAPPED:\n  - nested item, not a description",
                    "-\n  [~] FEAT-UNMAPPED: GitLab inapplicable box on the next line.",
                    "<li>[~] FEAT-UNMAPPED: GitLab inapplicable box in HTML.</li>"):
            with self.subTest(row=row):
                self.rebind_inventory_change(path, original + row + "\n")
                with self.assertRaisesRegex(flywheel.GateError, "entire feature/check inventory|malformed Markdown inventory row|checkbox"):
                    self.validate()

    def test_hidden_checkbox_on_a_valid_row_line_fails(self):
        path = self.repo / "features.md"
        for text in ("- [ ] FEAT-CLI: Existing. [X] FEAT-UNMAPPED: Hidden requirement.\n",
                     "- [ ] FEAT-CLI: Existing. <li>[ ] FEAT-UNMAPPED: Hidden HTML requirement.</li>\n",
                     "- [ ] FEAT-CLI: Existing.<br>- [ ] FEAT-UNMAPPED: Hidden requirement.\n",
                     "- [ ] FEAT-CLI: Existing.\f- [ ] FEAT-UNMAPPED: Hidden after form feed.\n",
                     "- [ ] FEAT-CLI: Existing.\u2028- [ ] FEAT-UNMAPPED: Hidden after line separator.\n",
                     "- [ ] FEAT-CLI: Existing. [~] FEAT-UNMAPPED: Hidden inapplicable box.\n",
                     "- [ ] FEAT-CLI: Existing.<br>- [\ufeff] FEAT-UNMAPPED: Hidden byte-order-mark box.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(path, text)
                with self.assertRaisesRegex(flywheel.GateError, "checkbox|malformed Markdown inventory row"):
                    self.validate()

    def test_non_ascii_digits_are_not_list_markers(self):
        # CommonMark ordered-list markers use ASCII digits only; "\u0661." renders as text with a stray box.
        self.rebind_inventory_change(self.repo / "features.md", "\u0661. [ ] FEAT-CLI: Not a list item.\n")
        with self.assertRaisesRegex(flywheel.GateError, "checkbox outside"):
            self.validate()

    def test_repeated_unterminated_html_input_is_rejected_quickly(self):
        self.rebind_inventory_change(self.repo / "features.md", "- [ ] FEAT-CLI: Existing.\n" + "<input " * 50000 + "\n")
        started = time.monotonic()
        with self.assertRaisesRegex(flywheel.GateError, "HTML input"):
            self.validate()
        self.assertLess(time.monotonic() - started, 5)

    def test_link_led_list_items_are_not_inventory_rows(self):
        text = ("- [ ] FEAT-CLI: Existing.\n  - [Spec](recipe.md) explains it.\n  1. [Recipe](recipe.md)\n"
                "* [Reference][ref] list item.\n- [Collapsed][] reference.\n* [Spec \\]](recipe.md) escaped bracket.\n"
                "- [Spec \\] more](recipe.md) escaped bracket mid-text.\n- [Spec \\[](recipe.md) escaped opening bracket.\n"
                "- [Spec](<recipe file.md>) angle destination.\n- [Spec](recipe.md \"Title\") titled link.\n"
                "- [Spec](recipe.md 'Title') single-quoted title.\n- [Spec](recipe_(v2).md) balanced parentheses.\n"
                "- [Spec]( recipe.md ) padded destination.\n- [Spec]() empty destination.\n"
                # C7-CX-03 and claude-006 notes: any link form is fine when the item names no inventory ID.
                "* [Spec](<a\\>b>) escaped angle.\n- [Spec](<x\\>y>) escaped angle close.\n* [Spec]( \"hello world\" ) title only.\n- [Spec] shortcut reference.\n"
                "- [Spec [nested]](recipe.md) nested brackets.\n- [`a]`](recipe.md) code span label.\n- [TODO] plain bracketed prose.\n"
                "\n[ref]: recipe.md\n[Spec]: recipe.md\n")
        self.rebind_inventory_change(self.repo / "features.md", text)
        self.assertEqual(self.validate()["feature_count"], 1)

    def test_description_may_wrap_onto_an_indented_next_line(self):
        for text in ("- [ ] FEAT-CLI:\n  Observable fixture feature.\n", "> - [x] FEAT-CLI:\n>   Quoted wrapped description.\n",
                     "- > - [ ] FEAT-CLI:\n  >   Nested quote wrapped description.\n",
                     ">  > - [ ] FEAT-CLI:\n>  >   Spaced nested quote description.\n",
                     "> > - [ ] FEAT-CLI:\n>   >   Differently spaced nested quote description.\n",
                     "1. [ ] FEAT-CLI:\t\n\tTab-indented description.\r\n",
                     "- [ ] FEAT-CLI:\n  `code` led description.\n", '- [ ] FEAT-CLI:\n  "Quoted" description.\n',
                     "- [ ] FEAT-CLI:\n  2026 roadmap item.\n", "  - [ ] FEAT-CLI:\n    Indented item description.\n",
                     # C9-CX-02: one tab may span the indents of nested list items.
                     "- - [ ] FEAT-CLI:\n\tDescription.\n", "- - [ ] FEAT-CLI:\n \tDescription.\n", "1. - [ ] FEAT-CLI:\n\t Description.\n",
                     # A '>' consumes one column of a following tab; the rest of the tab is indentation.
                     "> - [ ] FEAT-CLI:\n>\tTab after the quote marker.\n", "> -\t[ ] FEAT-CLI:\n>\tTab after marker and quote.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", text)
                self.assertEqual(self.validate()["feature_count"], 1)

    def test_wrapped_description_must_stay_at_the_rows_quote_depth(self):
        # Uses the mapped FEAT-CLI row so only the missing description can block.
        for text in ("- [ ] FEAT-CLI:\n", "- [ ] FEAT-CLI:\nNot indented.\n", "- [ ] FEAT-CLI:\n\n  Paragraph after a blank line.\n",
                     "- [ ] FEAT-CLI:\n>   A new blockquote is not a continuation.\n",
                     "> - [ ] FEAT-CLI:\n    Leaving the blockquote is not a continuation.\n",
                     "- [ ] FEAT-CLI:\n  >Description.\n", "> - [ ] FEAT-CLI:\n>  > Description.\n",
                     "> - [ ] FEAT-CLI:\n> Description.\n", "> - [ ] FEAT-CLI:\n  > Description.\n",
                     "> > - [ ] FEAT-CLI:\n> >Description.\n", "- [ ] FEAT-CLI:\n     \n", "> - [ ] FEAT-CLI:\n> >\n",
                     "- [~] FEAT-CLI: GitLab inapplicable box is not a canonical row.\n",
                     "- [ ] FEAT-CLI:\n  \u00a0\n", "- [ ] FEAT-CLI:\n  \f\v\n", "- [ ] FEAT-CLI:\n \u3000\u2028\u2029\n",
                     "> - [ ] FEAT-CLI:\n>   \u00a0\n",
                     # V6C-02: continuations that render no description, or leave the row's containers.
                     "- [ ] FEAT-CLI:\n  ---\n", "- [ ] FEAT-CLI:\n  ***\n", "- [ ] FEAT-CLI:\n  ===\n", "- [ ] FEAT-CLI:\n  #\n",
                     "- [ ] FEAT-CLI:\n  # Heading\n", "- [ ] FEAT-CLI:\n  ```\n", "- [ ] FEAT-CLI:\n  ~~~\n",
                     "- [ ] FEAT-CLI:\n  <div>\n", "- [ ] FEAT-CLI:\n  \ufeff\n", "- [ ] FEAT-CLI:\n  \u200b\n",
                     "- > - [ ] FEAT-CLI:\n>   Column-zero quote opens a new blockquote.\n",
                     "- > - [ ] FEAT-CLI:\n >   Under-indented quote opens a new blockquote.\n",
                     "  - [ ] FEAT-CLI:\n  Under-indented for the item.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", text)
                with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
                    self.validate()

    def test_same_line_description_may_start_with_any_unicode_space(self):
        for text in ("- [ ] FEAT-CLI: \u00a0Observable fixture feature.\n", "- [ ] FEAT-CLI:\u3000Observable fixture feature.\n",
                     "- [ ] FEAT-CLI:\u00a0Observable fixture feature.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", text)
                self.assertEqual(self.validate()["feature_count"], 1)

    def test_same_line_description_must_be_visible(self):
        for text in ("- [ ] FEAT-CLI: \ufeff\n", "- [ ] FEAT-CLI: \u200b\n", "- [ ] FEAT-CLI:\u3000\n", "- [ ] FEAT-CLI: \u00a0\n",
                     # V7C-05: characters that render blank are not a description.
                     "- [ ] FEAT-CLI: \u3164\n", "- [ ] FEAT-CLI: \u2800\n", "- [ ] FEAT-CLI: \u034f\n", "- [ ] FEAT-CLI:\n  \"\u3164\"\n",
                     "- [ ] FEAT-CLI:Observable fixture feature.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", text)
                with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
                    self.validate()

    def test_whitespace_only_continuation_is_rejected_quickly(self):
        self.rebind_inventory_change(self.repo / "features.md", "- [ ] FEAT-CLI:\n" + " \t" * 40000 + "\n")
        started = time.monotonic()
        with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
            self.validate()
        self.assertLess(time.monotonic() - started, 3)

    def test_bracketed_typos_cannot_hide_a_would_be_row(self):
        for text in ("- [ ] FEAT-CLI: Existing.\n- [] FEAT-X: Empty box.\n", "- [ ] FEAT-CLI: Existing.\n- [TODO] FEAT-X: Tag.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [\\] FEAT-X: Escaped bracket.\n", "- [ ] FEAT-CLI: Existing.\n- [WIP FEAT-X: Unclosed bracket.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO]( FEAT-X: Incomplete inline link.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO][ FEAT-X: Incomplete reference link.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO](x FEAT-X: Unclosed destination.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO](<x FEAT-X: Unclosed angle destination.\n",
                     '- [ ] FEAT-CLI: Existing.\n- [TODO](x "title FEAT-X: Unterminated title.)\n',
                     "- [ ] FEAT-CLI: Existing.\n- [TODO](a b) FEAT-X: Space in destination is not a link.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO](a(b) FEAT-X: Unbalanced parenthesis.\n",
                     # C7-CX-01 / C7-CX-02: invalid targets or labels, and even complete links, cannot exempt an item naming an ID.
                     "- [ ] FEAT-CLI: Existing.\n- [TODO](a\\ b) FEAT-X: Escaped space.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO[unfinished](x) FEAT-X: Unmatched label bracket.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO][a[b] FEAT-X: Malformed reference.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [Spec](recipe.md) FEAT-X: Complete link before an ID.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [Spec](recipe.md) covers CHECK-X.\n",
                     "- [ ] FEAT-CLI: Existing.\n> 1. [TODO] LEARN-X: Quoted ordered typo.\n",
                     # V7C-01 / V7C-02 / V7C-03: link shapes the Claude verifier found exempting a would-be row.
                     "- [ ] FEAT-CLI: Existing.\n- [TODO](<x\\>) FEAT-X: Escaped angle close.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO [spec](recipe.md) FEAT-X: Link inside text.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO `](recipe.md)` FEAT-X: Code span.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [TODO][] FEAT-X: Undefined collapsed reference.\n",
                     # V8C-02: escaped or entity-encoded spellings render as the same would-be row.
                     "- [ ] FEAT-CLI: Existing.\n- [TODO] FEAT\\-X: Escaped hyphen.\n",
                     "- [ ] FEAT-CLI: Existing.\n- [] FEAT&#45;X: Entity hyphen.\n",
                     "- [ ] FEAT-CLI: Existing.\n- \\[] FEAT-X: Escaped bracket.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", text)
                with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
                    self.validate()

    def test_item_starting_on_the_next_line_is_still_a_would_be_row(self):
        # V8C-01: a list item may start with a blank line, so its content begins on the next line.
        for text in ("-\n  [TODO] FEAT-X: Hidden.\n", "-\n  [] FEAT-X: Hidden.\n", "1.\n   [TODO] FEAT-X: Hidden.\n",
                     "> -\n>   [TODO] FEAT-X: Hidden.\n", "- -\n    [WIP FEAT-X: Hidden.\n", "-\n  [Spec](recipe.md) FEAT-X: Hidden.\n",
                     "-   \n  [TODO] FEAT-X: Trailing spaces after the marker.\n",
                     # C9-CX-01: one tab spanning nested indents.
                     "- -\n\t[TODO] FEAT-X: Hidden.\n", "- -\n \t[TODO] FEAT-X: Hidden.\n", "1. -\n\t [TODO] FEAT-X: Hidden.\n",
                     "> -\n>\t[TODO] FEAT-X: Tab partly consumed by the quote marker.\n", ">\t-\n>\t  [TODO] FEAT-X: Tabbed quote.\n",
                     # V9C-01 variants.
                     "- 1.\n\t [TODO] FEAT-X: Hidden.\n", "- -\n\t[] CHECK-X: Hidden.\n", "\n- -\n\t[TODO] FEAT-X: After a blank line.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", "- [ ] FEAT-CLI: Existing.\n" + text)
                with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
                    self.validate()
        # Not item content (under-indented, or after a blank line), or naming no ID: left alone.
        for text in ("-\n [TODO] FEAT-X: Paragraph after an empty item.\n", "-\n\n  [TODO] FEAT-X: After a blank line.\n",
                     "-\n  [Spec](recipe.md) explains it.\n", "-\n  Plain text item.\n",
                     "1. -\n\t[TODO] FEAT-X: One column short of the nested item.\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(self.repo / "features.md", "- [ ] FEAT-CLI: Existing.\n" + text)
                self.assertEqual(self.validate()["feature_count"], 1)

    def test_pathological_link_targets_are_rejected_quickly(self):
        for tail in (" " * 100000, "(" * 100000, "x" + " " * 100000 + '"' * 2, '<' * 100000, "\\" * 100000):
            with self.subTest(tail=tail[:3]):
                self.rebind_inventory_change(self.repo / "features.md", "- [ ] FEAT-CLI: Existing.\n- [L](" + tail + " FEAT-X: Hidden.\n")
                started = time.monotonic()
                with self.assertRaisesRegex(flywheel.GateError, "malformed Markdown inventory row"):
                    self.validate()
                self.assertLess(time.monotonic() - started, 3)

    def test_large_valid_inventory_is_linear_time(self):
        rows = "".join(f"- [ ] FEAT-R{n}: Row {n}.\n" for n in range(60000))
        (self.repo / "large.md").write_text(rows)
        ref = {"path": "large.md", "sha256": flywheel.digest((self.repo / "large.md").read_bytes())}
        started = time.monotonic()
        self.assertEqual(len(flywheel.inventory(self.repo, ref, "FEAT-")), 60000)
        self.assertLess(time.monotonic() - started, 3)

    def test_equivalent_line_endings_and_bom_still_count_the_row(self):
        path = self.repo / "features.md"
        for text in ("- [ ] FEAT-CLI: Existing.\r\n", "- [ ] FEAT-CLI: Existing.\r", "\ufeff- [x] FEAT-CLI: Existing.\n",
                     "Intro with a [link](recipe.md).\n\n- [ ] FEAT-CLI: Existing, see [recipe](recipe.md).\n"):
            with self.subTest(text=text):
                self.rebind_inventory_change(path, text)
                self.assertEqual(self.validate()["feature_count"], 1)

    def test_harness_names_are_case_insensitive_for_independence_rules(self):
        self.rejected(lambda: self.receipt["executors"][1].update(harness="Codex"), "cross-harness")

    def set_harnesses(self, author, peer, cross):
        changed = copy.deepcopy(self.plan)
        changed["authors"][0]["harness"] = author
        write_json(self.plan_path, changed)
        plan_hash = flywheel.digest(self.plan_path.read_bytes())
        self.receipt["plan_sha256"] = plan_hash
        for record in (*self.receipt["runs"], self.receipt["outside_review"], self.receipt["final_verification"]):
            record["plan_sha256"] = plan_hash
        self.receipt["executors"][0]["harness"] = peer
        self.receipt["executors"][1]["harness"] = cross

    def test_claude_authored_work_requires_codex_regardless_of_case(self):
        self.set_harnesses("Claude", "claude", "gemini")
        with self.assertRaisesRegex(flywheel.GateError, "requires Codex"):
            self.validate()

    def test_claude_code_alias_is_the_claude_harness(self):
        # One real harness under two spellings must not pass as same-harness + cross-harness.
        self.set_harnesses("claude-code", "claude-code", "claude")
        with self.assertRaisesRegex(flywheel.GateError, "cross-harness"):
            self.validate()

    def test_claude_code_author_cannot_bypass_codex_verification(self):
        self.set_harnesses("claude-code", "claude-code", "gemini")
        with self.assertRaisesRegex(flywheel.GateError, "requires Codex"):
            self.validate()

    def test_claude_code_alias_spellings_pass_with_real_codex_verification(self):
        for author, peer in (("claude-code", "claude"), ("Claude Code", "claude_code"), ("claude", "CLAUDE-CODE")):
            with self.subTest(author=author, peer=peer):
                self.set_harnesses(author, peer, "codex")
                self.assertEqual(self.validate()["status"], "pass")

    def test_unknown_harness_is_rejected(self):
        for author, peer, cross in (("claude-opus", "claude", "codex"), ("codex", "codex", "gpt-5"), ("codex", "codex", "claude-opus")):
            with self.subTest(author=author, peer=peer, cross=cross):
                self.set_harnesses(author, peer, cross)
                with self.assertRaisesRegex(flywheel.GateError, "unknown harness"):
                    self.validate()

    def test_missing_capability_is_not_qualified_execution(self):
        self.rejected(lambda: self.receipt["executors"][0].update(capabilities=["unrelated"]), "lacks required capability")

    def test_payment_plan_without_sandbox_is_rejected(self):
        changed = copy.deepcopy(self.plan)
        changed["one_way_doors"] = [{"id": "PAY-1", "kind": "payment", "scope": "synthetic test account only", "scenario_ids": ["cli"]}]
        write_json(self.plan_path, changed)
        self.receipt["plan_sha256"] = flywheel.digest(self.plan_path.read_bytes())
        with self.assertRaisesRegex(flywheel.GateError, "sandbox/test-mode"):
            self.validate()


if __name__ == "__main__":
    unittest.main()
