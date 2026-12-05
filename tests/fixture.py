"""Synthetic evidence fixtures for validator tests, never real product proof."""
import datetime as dt
import importlib.util
import json
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("flywheel", PROJECT / "scripts/flywheel.py")
flywheel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flywheel)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def setup_fixture(repo):
    subprocess.run(["git", "init", "-q", "--initial-branch=main", str(repo)], check=True)
    (repo / "source.txt").write_text("controlled source fixture\n")
    (repo / ".gitignore").write_text("ignored.txt\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture baseline"], check=True)
    dossier = repo / "docs/2026/20261205.00"
    dossier.mkdir(parents=True)
    (repo / "features.md").write_text("- [ ] FEAT-CLI: Observable fixture feature.\n")
    (repo / "checklist.md").write_text("- [ ] LEARN-STALE: Reject stale inputs.\n")
    (repo / "recipe.md").write_text("Actual test fixture recipe, not an executed product journey.\n")
    (dossier / "scope.md").write_text("Synthetic accepted fixture contract.\n")
    def ref(relative, kind=None):
        data = (repo / relative).read_bytes()
        result = {"path": relative, "sha256": flywheel.digest(data)}
        if kind:
            result["kind"] = kind
        return result
    evidence = []
    for kind in ("action-log", "native-report", "effect-readback", "cleanup", "recording"):
        relative = f"docs/2026/20261205.00/{kind}.txt"
        (repo / relative).write_text(f"Synthetic {kind} fixture, not real execution evidence.\n")
        evidence.append(ref(relative, kind))
    for name in ("sensitivity", "review", "final"):
        (dossier / f"{name}.txt").write_text(f"Synthetic {name} fixture.\n")
    candidate = {**flywheel.snapshot(repo), "build_id": "controlled-fixture"}
    environment = {"kind": "development", "profile": "isolated-test", "config_sha256": flywheel.digest(b"test-config"), "fixture_sha256": flywheel.digest(b"fixture")}
    plan = {"schema_version": 1, "change_id": "20261205.00", "candidate": candidate, "authors": [{"id": "builder", "harness": "codex", "context_id": "build-context"}], "acceptance": ref("docs/2026/20261205.00/scope.md"), "features": ref("features.md"), "checklist": ref("checklist.md"), "production_environment": "production-eu", "one_way_doors": [], "scenarios": [{"id": "cli", "required": True, "surface": "cli", "feature_ids": ["FEAT-CLI"], "check_ids": ["LEARN-STALE"], "oracle": "Reject stale candidate; accept matching independent records.", "negative_case": "A changed source cannot reuse prior evidence.", "capability": "python-cli", "eligible_verifiers": ["peer", "cross"], "requires_remote": False, "sensitivity_required": True, "recipe": ref("recipe.md"), "environment": environment}]}
    plan_path = dossier / "plan.json"
    write_json(plan_path, plan)
    plan_hash = flywheel.digest(plan_path.read_bytes())
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    actors = [{"id": who, "harness": harness, "context_id": f"{who}-context", "qualification": "Synthetic validator fixture only.", "capabilities": ["python-cli"]} for who, harness in (("peer", "codex"), ("cross", "claude"))]
    runs = [{"id": f"run-{who}", "scenario_id": "cli", "executor_id": who, "candidate": candidate, "plan_sha256": plan_hash, "recipe_sha256": plan["scenarios"][0]["recipe"]["sha256"], "environment": environment, "started_at": now, "finished_at": now, "verdict": "pass", "test_count": 1, "native_exit_code": 0, "evidence": evidence, "sensitivity": {"known_bad_rejected": True, "evidence": ref("docs/2026/20261205.00/sensitivity.txt")}, "cleanup_status": "pass"} for who in ("peer", "cross")]
    receipt = {"schema_version": 1, "candidate": candidate, "plan_sha256": plan_hash, "executors": actors, "runs": runs, "prior_attempts": [], "findings": [], "integration_owner": "integration-owner", "outside_review": {"reviewer_id": "peer", "candidate": candidate, "plan_sha256": plan_hash, "decision": "pass", "record": ref("docs/2026/20261205.00/review.txt"), "categories": {c: "pass" for c in flywheel.REVIEW_CATEGORIES}}, "final_verification": {"verifier_id": "cross", "candidate": candidate, "plan_sha256": plan_hash, "decision": "pass", "record": ref("docs/2026/20261205.00/final.txt")}}
    receipt_path = dossier / "receipt.json"
    write_json(receipt_path, receipt)
    return plan, receipt, plan_path, receipt_path
