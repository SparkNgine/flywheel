#!/usr/bin/env python3
"""Check authored documentation, obvious private patterns and vendored hashes.

This narrow detector is not a comprehensive secret scanner or license opinion.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def check():
    errors, count = [], 0
    manifest = json.loads((ROOT / "third_party/source-manifest.json").read_text())
    for item in manifest["sources"]:
        path = ROOT / item["local_path"]
        if not path.resolve().is_relative_to(ROOT) or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            errors.append(f"missing/changed source snapshot: {item['local_path']}")
        count += 1
    restricted = ROOT / "third_party/verification-sources/anthropics--claude-plugins-official/plugins/claude-security"
    if restricted.exists():
        errors.append("restricted source must not be redistributed")
    doc_count = 0
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in {".git", "third_party", "__pycache__", "output"} for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix not in {".md", ".py", ".json", ".yml", ".example", ".txt", ".cast"}:
            continue
        body = path.read_text(encoding="utf-8")
        if re.search(r"/Users/[A-Za-z0-9_-]+/|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|\bsk_live_[A-Za-z0-9]+|\bgh[pousr]_[A-Za-z0-9]{20,}", body):
            errors.append(f"private-path/credential pattern: {path.relative_to(ROOT)}")
        if path.suffix == ".json":
            try:
                json.loads(body)
            except ValueError:
                errors.append(f"invalid JSON: {path.relative_to(ROOT)}")
        if path.suffix != ".md":
            continue
        doc_count += 1
        if "Last updated:" not in body:
            errors.append(f"missing Last updated: {path.relative_to(ROOT)}")
        for raw in re.findall(r"(?<!!)\[[^\]]+\]\(([^\n)]+)\)", body):
            target = raw.split("#", 1)[0].strip("<>")
            if not target or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            resolved = (path.parent / unquote(target)).resolve()
            if not resolved.is_relative_to(ROOT) or not resolved.exists():
                errors.append(f"unresolved local link: {path.relative_to(ROOT)} -> {raw}")
    return {"pass": not errors, "source_hashes_checked": count, "authored_markdown_checked": doc_count, "errors": errors, "scope": "local links, dates, JSON syntax, narrow public-safety patterns and pinned-source integrity only"}


if __name__ == "__main__":
    result = check()
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["pass"] else 1)
