#!/usr/bin/env python3
"""Flywheel's dependency-free, fail-closed evidence metadata gate.

This validates supplied records. It does not execute product tests, authenticate
people, issue credentials, or authorize any external/production operation.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

VERSION = "0.1.0"
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
# Any Markdown task-list item is an inventory row, whatever its bullet/ordered marker, indentation,
# blockquote, or nesting (including several container markers on one line, e.g. "- - [ ]").
_MARKER = r"(?:[-*+]|[0-9]{1,9}[.)])"  # CommonMark ordered markers use ASCII digits only
TASK_ITEM = r"^[ \t]*(?:>[ \t]*|" + _MARKER + r"[ \t]+)*" + _MARKER + r"[ \t]+"
# A list item whose content starts with "[" is a would-be inventory row (so typos such as "[]", "[TODO]",
# an unclosed "[WIP" or an incomplete "[TODO](" fail as malformed), unless it starts with a complete inline
# or full/collapsed reference link (see link_item()). Link text may contain backslash-escaped characters.
INVENTORY_ROW = re.compile(TASK_ITEM + r"\[")
LINK_LABEL = re.compile(TASK_ITEM + r"\[(?:\\.|[^\]\\\n])*\]")
REFERENCE_LABEL = re.compile(r"\[(?:\\.|[^\]\\\n])*\]")
INVENTORY = re.compile(TASK_ITEM + r"(?P<box>\[[ xX]\])[ \t]+(?P<id>(?:FEAT|CHECK|LEARN)-[A-Z0-9_-]+):(?P<rest>.*)$")
MARKER = re.compile(_MARKER)
LIST_MARKER = re.compile(r"[ \t]*" + _MARKER + r"(?:[ \t]|$)")
# Anything a repository renderer may draw as a checkbox: a box holding x/X, "~" (GitLab's inapplicable
# item), any Unicode whitespace (including line breaks, form feed, U+2028 and no-break space) or U+FEFF, which
# JavaScript-based renderers treat as whitespace. HTML input
# elements are rejected outright rather than parsed, because quoting and character references make
# attribute matching unreliable.
CHECKBOX = re.compile(r"\[[\sxX~\ufeff]\]")
HTML_INPUT = re.compile(r"<input(?![A-Za-z0-9-])", re.I)
# Canonical coding harnesses and accepted spellings (after case-folding and separator normalization).
HARNESSES = {
    "claude": {"claude", "claude-code"},
    "codex": {"codex", "codex-cli", "openai-codex"},
    "gemini": {"gemini", "gemini-cli"},
    "grok": {"grok", "grok-cli"},
}
HARNESS_ALIASES = {alias: name for name, aliases in HARNESSES.items() for alias in aliases}
DOSSIER = re.compile(r"docs/\d{4}/\d{8}\.\d{2}(?:/|$)")
REVIEW_CATEGORIES = {"product", "architecture", "code-quality", "verification", "gate-integrity", "security-privacy"}
SURFACES = {"web", "android", "ios", "robotics", "cli", "api", "library", "desktop", "docs", "infrastructure"}
DOORS = {"delete", "email-send", "email-unsend", "payment", "publish", "migration", "permissions", "physical"}
ROOT = Path(__file__).resolve().parents[1]


class GateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def local_path(repo: Path, value: str) -> Path:
    require(nonempty(value), "missing repository-relative path")
    path = Path(value)
    require(not path.is_absolute() and ".." not in path.parts, "path must stay inside repository")
    target = repo / path
    require(target.resolve().is_relative_to(repo.resolve()), "symlink escapes repository")
    require(".git" not in path.parts and ".git" not in target.resolve().relative_to(repo.resolve()).parts, "git internals are not evidence or initialization targets")
    return target


def read_json(path: Path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"duplicate JSON key: {key}")
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def artifact(repo: Path, ref: dict) -> Path:
    require(isinstance(ref, dict), "missing artifact reference")
    path = local_path(repo, ref.get("path"))
    require(path.is_file(), f"missing artifact: {ref.get('path')}")
    data = path.read_bytes()
    require(bool(data), f"empty artifact: {ref.get('path')}")
    require(SHA256.fullmatch(str(ref.get("sha256", ""))), "invalid artifact SHA-256")
    require(digest(data) == ref["sha256"], f"artifact digest mismatch: {ref['path']}")
    return path


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False)
    require(result.returncode == 0, "git inspection failed; target must be an initialized repository with HEAD")
    return result.stdout


def snapshot(repo: Path):
    """Hash nonignored source bytes, paths and mode, excluding change dossiers.

    Dossiers are separately pinned by plan/evidence hashes to avoid circularity.
    Tracked files remain included even when an ignore rule matches them.
    """
    revision = git(repo, "rev-parse", "HEAD").decode().strip()
    names = set(git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0")) - {b""}
    records = []
    for raw in sorted(names):
        name = os.fsdecode(raw)
        if DOSSIER.match(name):
            continue
        path = local_path(repo, name)
        require(not path.is_symlink(), f"source symlinks need an explicit project adapter: {name}")
        if not path.exists():  # tracked deletion participates in the snapshot
            records.append([name, "deleted"])
            continue
        require(path.is_file(), f"unsupported source item (including submodules): {name}")
        records.append([name, path.stat().st_mode & 0o777, digest(path.read_bytes())])
    require(bool(records), "empty source inventory")
    return {"revision": revision, "source_sha256": digest(json.dumps(records, ensure_ascii=True, separators=(",", ":")).encode())}


def inventory(repo, ref, prefix):
    text = artifact(repo, ref).read_text(encoding="utf-8").removeprefix("\ufeff")
    # Split only on Markdown line endings; str.splitlines() would also split on form feed or U+2028.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    def line_of(position):
        return text.count("\n", 0, position) + 1
    html_input = HTML_INPUT.search(text)
    if html_input:
        raise GateError(f"HTML input element in Markdown inventory (line {line_of(html_input.start())}); checkboxes must be task-list rows")
    ids, boxes, offset = [], set(), 0
    lines = text.split("\n")
    for number, line in enumerate(lines, 1):
        if INVENTORY_ROW.match(line) and not link_item(line):
            row = INVENTORY.match(line)
            if row is not None:
                rest = row.group("rest")
                if visible(rest):  # description on the ID's line, after any Unicode space
                    described = rest[:1].isspace()
                else:  # otherwise only spaces/tabs may follow, and the description wraps to the next line
                    following = lines[number] if number < len(lines) else ""
                    described = rest.strip(" \t") == "" and wrapped_description(line, row.start("box"), following)
                if not described:
                    row = None
            require(row is not None, f"malformed Markdown inventory row (line {number}); every checkbox needs a valid stable ID and a description on its line or an indented next line")
            ids.append(row.group("id"))
            boxes.add(offset + row.start("box"))
        offset += len(line) + 1
    # Every checkbox-like token in the file must be the box of exactly one valid row, so nothing that
    # renders as a checkbox (same line, next line, inline HTML) can silently drop out of coverage.
    for box in CHECKBOX.finditer(text):
        if box.start() not in boxes:  # build the message only on failure: line_of() is O(file size)
            raise GateError(f"checkbox outside a valid Markdown inventory row (line {line_of(box.start())}); it would silently drop coverage")
    require(len(ids) == len(set(ids)), "duplicate Markdown inventory IDs")
    require(all(x.startswith(prefix) for x in ids), "wrong ID type in inventory")
    require(bool(ids), "empty Markdown inventory is not passing coverage")
    return set(ids)


def inline_link_target(text):
    """True if text starts with a complete CommonMark inline link target: "(" optional whitespace, a
    destination ("<...>" or non-whitespace with balanced, escapable parentheses), an optional title quoted
    with "...", '...' or (...) after whitespace, optional whitespace, then ")". Linear scan, no regex."""
    size = len(text)

    def skip_blank(index):
        while index < size and text[index] in " \t":
            index += 1
        return index

    if not text.startswith("("):
        return False
    index = skip_blank(1)
    if index < size and text[index] == "<":
        close = text.find(">", index + 1)
        if close < 0 or text.find("<", index + 1, close) >= 0:
            return False
        index = close + 1
    else:
        depth = 0
        while index < size:
            char = text[index]
            if char == "\\" and index + 1 < size:
                index += 2
                continue
            if char in " \t" or ord(char) < 0x20:
                break
            if char == "(":
                depth += 1
            elif char == ")":
                if depth == 0:
                    break
                depth -= 1
            index += 1
        if depth:
            return False
    after = skip_blank(index)
    if after > index and after < size and text[after] in "\"'(":
        closer = ")" if text[after] == "(" else text[after]
        index = after + 1
        while index < size and text[index] != closer:
            index += 2 if text[index] == "\\" else 1
        if index >= size:
            return False
        after = skip_blank(index + 1)
    return after < size and text[after] == ")"


def link_item(line):
    """True if a list item's content starts with a complete inline, full or collapsed reference link."""
    label = LINK_LABEL.match(line)
    if label is None:
        return False
    rest = line[label.end():]
    return inline_link_target(rest) or REFERENCE_LABEL.match(rest) is not None


def quote_prefix(line):
    """Return (blockquote depth, remaining content) for a Markdown line, without regex backtracking.

    Each '>' may be preceded by spaces/tabs and consumes one optional following space or tab, as in
    CommonMark; anything left over is the line's content, including its indentation.
    """
    depth = position = 0
    while True:
        cursor = position
        while cursor < len(line) and line[cursor] in " \t":
            cursor += 1
        if cursor == len(line) or line[cursor] != ">":
            return depth, line[position:]
        depth += 1
        position = cursor + 1
        if position < len(line) and line[position] in " \t":
            position += 1


def visible(text):
    """True if text holds a character that renders: not whitespace, a separator, a control or a format
    character such as U+FEFF or a zero-width space."""
    return any(unicodedata.category(char)[0] not in "ZC" for char in text)


def advance(column, char):
    """Column after a space or tab, with CommonMark's tab stops of 4."""
    return column + 4 - column % 4 if char == "\t" else column + 1


def containers(prefix):
    """The containers a row's prefix opens, outermost first: ">" for a blockquote, or for a list item the
    number of columns (leading indent, marker and following spaces) a continuation must be indented by."""
    found, index, column = [], 0, 0
    while index < len(prefix):
        start = column
        while index < len(prefix) and prefix[index] in " \t":
            column, index = advance(column, prefix[index]), index + 1
        if index == len(prefix):
            break
        if prefix[index] == ">":
            found.append(">")
            index, column = index + 1, column + 1
            if index < len(prefix) and prefix[index] in " \t":  # '>' consumes one optional space
                column, index = advance(column, prefix[index]), index + 1
            continue
        marker = MARKER.match(prefix, index)
        index, column = marker.end(), column + len(marker.group())
        while index < len(prefix) and prefix[index] in " \t":
            column, index = advance(column, prefix[index]), index + 1
        found.append(column - start)
    return found


def wrapped_description(row_line, box_start, following):
    """An empty row description may continue on the next line only if that line re-enters every container
    of the row (each '>' in order, each list item's full indent), so CommonMark keeps it in the row's
    paragraph, and then starts with ordinary text rather than a new block (list, quote, heading, break,
    fence or HTML)."""
    index = column = 0
    for container in containers(row_line[:box_start]):
        if container == ">":
            while index < len(following) and following[index] in " \t":
                column, index = advance(column, following[index]), index + 1
            if index == len(following) or following[index] != ">":
                return False
            index, column = index + 1, column + 1
            if index < len(following) and following[index] in " \t":
                column, index = advance(column, following[index]), index + 1
        else:
            target = column + container
            while column < target and index < len(following) and following[index] in " \t":
                column, index = advance(column, following[index]), index + 1
            if column < target:
                return False
    content = following[index:].lstrip(" \t")
    first = content[:1]
    return (first.isalnum() or (first != "" and first in "`\"'([" and not content.startswith("```"))) and not LIST_MARKER.match(content)


def harness(value):
    """Canonical harness name, so case, separator or alias variants cannot pose as another harness."""
    require(isinstance(value, str), "unknown harness: missing")
    key = re.sub(r"[\s_]+", "-", value.strip().casefold())
    require(key in HARNESS_ALIASES, f"unknown harness: {value!r}; use one of {', '.join(sorted(HARNESSES))}")
    return HARNESS_ALIASES[key]


def timestamp(value):
    require(nonempty(value), "missing run timestamp")
    date = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(date.tzinfo is not None, "timestamps need an explicit timezone")
    return date


def validate(repo: Path, plan_path: Path, receipt_path: Path, stage="verification", approval_path=None):
    plan = read_json(plan_path)
    receipt = read_json(receipt_path)
    require(plan.get("schema_version") == 1 and receipt.get("schema_version") == 1, "unsupported schema version")
    change = plan.get("change_id", "")
    require(re.fullmatch(r"\d{8}\.\d{2}", change) is not None, "change ID must be YYYYMMDD.xx")
    dt.datetime.strptime(change[:8], "%Y%m%d")
    candidate = plan.get("candidate")
    require(isinstance(candidate, dict), "missing candidate identity")
    observed = snapshot(repo)
    require(candidate.get("revision") == observed["revision"] and candidate.get("source_sha256") == observed["source_sha256"], "candidate source identity is stale")
    require(nonempty(candidate.get("build_id")), "candidate needs actual build/runtime identity")
    require(receipt.get("candidate") == candidate, "receipt candidate mismatch")
    plan_hash = digest(plan_path.read_bytes())
    require(receipt.get("plan_sha256") == plan_hash, "receipt plan identity is stale")
    artifact(repo, plan.get("acceptance"))
    features = inventory(repo, plan.get("features"), "FEAT-")
    checks = inventory(repo, plan.get("checklist"), ("CHECK-", "LEARN-"))
    authors = plan.get("authors", [])
    require(isinstance(authors, list) and bool(authors), "implementation authors must be recorded")
    author_ids, author_harnesses, author_contexts = set(), set(), set()
    for author in authors:
        require(all(nonempty(author.get(k)) for k in ("id", "harness", "context_id")), "author identity/harness/context missing")
        require(author["id"] not in author_ids, "duplicate author identity")
        author_ids.add(author["id"])
        author_harnesses.add(harness(author["harness"]))
        author_contexts.add(author["context_id"])
    actors = {}
    contexts = set()
    for actor in receipt.get("executors", []):
        require(all(nonempty(actor.get(k)) for k in ("id", "harness", "context_id", "qualification")), "executor identity/qualification missing")
        require(actor["id"] not in actors and actor["id"] not in author_ids, "executor must be a unique non-author")
        require(actor["context_id"] not in author_contexts and actor["context_id"] not in contexts, "executor requires a separate non-author context")
        require(isinstance(actor.get("capabilities"), list) and bool(actor["capabilities"]), "executor capability missing")
        actors[actor["id"]] = {**actor, "harness": harness(actor["harness"])}
        contexts.add(actor["context_id"])
    require(bool(actors), "no independent executors")
    scenarios = {}
    mapped_features, mapped_checks = set(), set()
    for scenario in plan.get("scenarios", []):
        sid = scenario.get("id")
        require(nonempty(sid) and sid not in scenarios, "missing or duplicate scenario ID")
        require(type(scenario.get("required")) is bool, f"{sid}: required must be boolean")
        require(scenario.get("surface") in SURFACES, f"{sid}: unsupported surface")
        require(all(nonempty(scenario.get(k)) for k in ("oracle", "capability", "negative_case")), f"{sid}: oracle/capability/negative case missing")
        require(type(scenario.get("requires_remote")) is bool, f"{sid}: explicit remote routing required")
        require(isinstance(scenario.get("eligible_verifiers"), list) and bool(scenario["eligible_verifiers"]), f"{sid}: no eligible verifiers")
        env = scenario.get("environment", {})
        require(env.get("kind") in {"development", "test", "sandbox"}, f"{sid}: verification target must be non-production")
        require(nonempty(env.get("profile")), f"{sid}: environment profile missing")
        require(all(SHA256.fullmatch(str(env.get(k, ""))) for k in ("config_sha256", "fixture_sha256")), f"{sid}: config/fixture identity missing")
        artifact(repo, scenario.get("recipe"))
        sf, sc = scenario.get("feature_ids", []), scenario.get("check_ids", [])
        require(isinstance(sf, list) and isinstance(sc, list), f"{sid}: inventory mapping must be lists")
        require(set(sf) <= features and set(sc) <= checks, f"{sid}: unknown feature/check mapping")
        require(type(scenario.get("sensitivity_required")) is bool, f"{sid}: sensitivity requirement must be explicit")
        require(not any(c.startswith("LEARN-") for c in sc) or scenario["sensitivity_required"], f"{sid}: learned checks need failure-sensitivity evidence")
        if scenario["required"]:
            mapped_features.update(sf)
            mapped_checks.update(sc)
        scenarios[sid] = scenario
    require(bool(scenarios), "empty scenario inventory")
    require(mapped_features == features and mapped_checks == checks, "entire feature/check inventory must map to required scenarios")
    doors = plan.get("one_way_doors")
    require(isinstance(doors, list), "explicit one_way_doors inventory required (empty only if none apply)")
    door_ids = set()
    for door in doors:
        require(nonempty(door.get("id")) and door["id"] not in door_ids, "missing/duplicate one-way door ID")
        require(door.get("kind") in DOORS and nonempty(door.get("scope")), "unknown one-way door or missing exact scope")
        ids = door.get("scenario_ids", [])
        require(isinstance(ids, list) and bool(ids) and set(ids) <= set(scenarios), "one-way door lacks verification scenarios")
        for sid in ids:
            require(scenarios[sid]["required"], "one-way verification cannot be optional")
            if door["kind"] == "payment":
                env = scenarios[sid]["environment"]
                require(env.get("payment_mode") in {"sandbox", "test"}, "payments require observed sandbox/test-mode environment")
        door_ids.add(door["id"])
    passing = {sid: set() for sid in scenarios}
    run_ids = set()
    for run in receipt.get("runs", []):
        rid, sid = run.get("id"), run.get("scenario_id")
        require(nonempty(rid) and rid not in run_ids, "missing or duplicate run ID")
        run_ids.add(rid)
        require(sid in scenarios, "receipt includes an unknown scenario")
        scenario = scenarios[sid]
        actor = actors.get(run.get("executor_id"))
        require(actor is not None and actor["id"] in scenario["eligible_verifiers"], f"{sid}: executor not eligible")
        require(scenario["capability"] in actor["capabilities"], f"{sid}: executor lacks required capability")
        require(run.get("candidate") == candidate and run.get("plan_sha256") == plan_hash, f"{sid}: stale run identity")
        require(run.get("recipe_sha256") == scenario["recipe"]["sha256"], f"{sid}: stale recipe identity")
        require(run.get("environment") == scenario["environment"], f"{sid}: environment mismatch")
        start, end = timestamp(run.get("started_at")), timestamp(run.get("finished_at"))
        require(start <= end <= dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=5), f"{sid}: invalid run time range")
        require(run.get("verdict") == "pass", f"{sid}: required/final run is not passing; retain old failures as prior attempts")
        require(type(run.get("test_count")) is int and run["test_count"] > 0, f"{sid}: zero/unknown executed checks")
        require(type(run.get("native_exit_code")) is int and run["native_exit_code"] == 0, f"{sid}: native execution failed or missing")
        evidence = run.get("evidence", [])
        require(isinstance(evidence, list), f"{sid}: missing evidence")
        kinds = set()
        for ref in evidence:
            artifact(repo, ref)
            kinds.add(ref.get("kind"))
        require({"action-log", "native-report", "effect-readback", "cleanup"} <= kinds, f"{sid}: missing actions/native report/effects/cleanup evidence")
        visual = scenario["surface"] in {"web", "android", "ios", "robotics", "desktop"}
        require(bool(kinds & ({"screenshot", "video"} if visual else {"recording", "video"})), f"{sid}: missing actual visual/terminal recording")
        if scenario["sensitivity_required"]:
            sensitivity = run.get("sensitivity", {})
            require(sensitivity.get("known_bad_rejected") is True, f"{sid}: intended defect rejection not demonstrated")
            artifact(repo, sensitivity.get("evidence"))
        require(run.get("cleanup_status") == "pass", f"{sid}: cleanup/evidence retention not confirmed")
        passing[sid].add(actor["harness"])
    for sid, scenario in scenarios.items():
        if not scenario["required"]:
            continue
        harnesses = passing[sid]
        require(author_harnesses <= harnesses and len(harnesses) >= 2, f"{sid}: independent same-harness and cross-harness runs required")
        require("claude" not in author_harnesses or "codex" in harnesses, f"{sid}: Claude-authored work requires Codex verification")
    for duty, field in (("outside_review", "reviewer_id"), ("final_verification", "verifier_id")):
        record = receipt.get(duty, {})
        require(record.get(field) in actors, f"{duty}: qualified non-author missing")
        require(record.get("decision") == "pass", f"{duty}: no passing independent verdict")
        require(record.get("candidate") == candidate and record.get("plan_sha256") == plan_hash, f"{duty}: stale candidate/packet")
        artifact(repo, record.get("record"))
    categories = receipt["outside_review"].get("categories", {})
    require(REVIEW_CATEGORIES <= set(categories) and all(categories[c] == "pass" for c in REVIEW_CATEGORIES), "outside review lacks required substantive review categories")
    require(isinstance(receipt.get("findings"), list), "explicit findings/dispositions required")
    for finding in receipt["findings"]:
        require(finding.get("blocking") is False or (finding.get("blocking") is True and finding.get("disposition") == "resolved"), "unresolved blocking finding")
        require(nonempty(finding.get("id")) and nonempty(finding.get("disposition")), "finding lacks identity/disposition")
        if finding.get("blocking"):
            artifact(repo, finding.get("recheck"))
    require(nonempty(receipt.get("integration_owner")), "integration owner missing")
    if stage == "production":
        require(approval_path is not None, "human exact-artifact production approval is missing")
        approval = read_json(approval_path)
        require(approval.get("actor_type") == "human" and nonempty(approval.get("actor_id")), "production approval must identify a human")
        require(approval["actor_id"] not in author_ids | set(actors), "an agent cannot impersonate human approval")
        require(approval.get("decision") == "approve" and approval.get("candidate") == candidate, "production approval is absent/stale")
        require(approval.get("plan_sha256") == plan_hash and approval.get("receipt_sha256") == digest(receipt_path.read_bytes()), "approval does not bind the final plan/receipt")
        require(nonempty(approval.get("environment")) and approval.get("environment") == plan.get("production_environment"), "approval production environment mismatch")
        require(approval.get("one_way_doors") == doors, "approval does not bind the exact one-way actions/scopes")
        timestamp(approval.get("approved_at"))
    return {"status": "pass", "stage": stage, "required_scenarios": sum(s["required"] for s in scenarios.values()), "feature_count": len(features), "check_count": len(checks), "candidate": candidate, "scope": "metadata integrity only; authenticated execution/approval provenance is enforced by trusted CI"}


def initialize(repo: Path):
    require(repo.is_dir(), "target repository directory does not exist")
    require((repo / ".git").exists(), "target must already be a git repository")
    files = {
        "ENGINEERING_OVERLORD.md": ROOT / "ENGINEERING_OVERLORD.md",
        "docs/testing/FEATURES.md": ROOT / "templates/FEATURES.md",
        "docs/testing/CHECKLIST.md": ROOT / "templates/CHECKLIST.md",
        ".agents/skills/flywheel-verify/SKILL.md": ROOT / "skills/flywheel-verify/SKILL.md",
    }
    targets = [(local_path(repo, name), source) for name, source in files.items()]
    require(all(not path.exists() and not path.is_symlink() for path, _ in targets), "init refuses to overwrite existing files; reconcile adoption manually")
    created = []
    try:
        for path, source in targets:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                created.append(path)
                handle.write(source.read_bytes())
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)  # only this invocation's newly created files
        raise
    return {"status": "initialized-not-qualified", "files": list(files), "next": "Load ENGINEERING_OVERLORD.md in native instructions; replace template inventories, qualify recipes/runners, and wire protected CI. No tests or production actions were run."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "snapshot", "gate"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--repo", type=Path, default=Path.cwd())
        if name == "gate":
            cmd.add_argument("--plan", type=Path, required=True, help="repository-relative accepted plan")
            cmd.add_argument("--receipt", type=Path, required=True, help="repository-relative final receipt")
            cmd.add_argument("--stage", choices=("verification", "production"), default="verification")
            cmd.add_argument("--approval", type=Path, help="repository-relative human approval record")
    args = parser.parse_args(argv)
    try:
        repo = args.repo.resolve()
        if args.command == "init":
            result = initialize(repo)
        elif args.command == "snapshot":
            result = snapshot(repo)
        else:
            result = validate(repo, local_path(repo, str(args.plan)), local_path(repo, str(args.receipt)), args.stage, local_path(repo, str(args.approval)) if args.approval else None)
        print(json.dumps(result, indent=2))
        return 0
    except (GateError, OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
