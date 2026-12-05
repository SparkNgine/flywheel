import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fixture import PROJECT, setup_fixture


class ActualCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(PROJECT / "scripts/flywheel.py"), *map(str, args)], capture_output=True, text=True)

    def test_help_and_version_are_real_public_entry_points(self):
        self.assertEqual(self.run_cli("--version").stdout.strip(), "0.1.0")
        self.assertIn("snapshot", self.run_cli("--help").stdout)

    def test_init_preserves_existing_content_and_rejects_repeat(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (repo / "keep.txt").write_text("untouched")
            result = self.run_cli("init", "--repo", repo)
            self.assertEqual(result.returncode, 0, result.stdout)
            report = json.loads(result.stdout)
            self.assertEqual(report["status"], "initialized-not-qualified")
            self.assertEqual(len(report["files"]), 4)
            before = {p: (repo / p).read_bytes() for p in report["files"]}
            result = self.run_cli("init", "--repo", repo)
            self.assertEqual(result.returncode, 1)
            self.assertIn("overwrite", result.stdout)
            self.assertEqual(before, {p: (repo / p).read_bytes() for p in before})
            self.assertEqual((repo / "keep.txt").read_text(), "untouched")

    def test_init_collision_has_no_partial_file_writes(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            target = repo / "docs/testing/FEATURES.md"
            target.parent.mkdir(parents=True)
            target.write_text("existing inventory")
            result = self.run_cli("init", "--repo", repo)
            self.assertEqual(result.returncode, 1)
            self.assertFalse((repo / "ENGINEERING_OVERLORD.md").exists())
            self.assertEqual(target.read_text(), "existing inventory")

    def test_snapshot_and_gate_roundtrip_through_actual_command(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            plan, receipt, pp, rp = setup_fixture(repo)
            result = self.run_cli("snapshot", "--repo", repo)
            self.assertEqual(json.loads(result.stdout)["source_sha256"], plan["candidate"]["source_sha256"])
            args = ("gate", "--repo", repo, "--plan", pp.relative_to(repo), "--receipt", rp.relative_to(repo))
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 0, result.stdout)
            (repo / "source.txt").write_text("regression")
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 1)
            self.assertIn("stale", result.stdout)

    def test_invalid_json_and_escaping_input_fail_cleanly(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            _, _, pp, rp = setup_fixture(repo)
            pp.write_text("not json")
            result = self.run_cli("gate", "--repo", repo, "--plan", pp.relative_to(repo), "--receipt", rp.relative_to(repo))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["status"], "blocked")
            result = self.run_cli("gate", "--repo", repo, "--plan", "../outside.json", "--receipt", rp.relative_to(repo))
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Traceback", result.stderr)

    def test_init_does_not_follow_symlink_into_git_internals(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (repo / ".agents").symlink_to(repo / ".git", target_is_directory=True)
            result = self.run_cli("init", "--repo", repo)
            self.assertEqual(result.returncode, 1)
            self.assertIn("git internals", result.stdout)
            self.assertFalse((repo / "ENGINEERING_OVERLORD.md").exists())

    def test_recording_retains_actual_output_exit_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "actual.cast"
            command = [sys.executable, str(PROJECT / "scripts/record_terminal.py"), "--output", str(path), "--", sys.executable, "-c", "print('observable actual output'); raise SystemExit(7)"]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 7)
            original = path.read_bytes()
            rows = [json.loads(line) for line in original.decode().splitlines()]
            self.assertEqual(rows[0]["version"], 2)
            self.assertIn("observable actual output", rows[1][2])
            repeated = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(repeated.returncode, 1)
            self.assertEqual(path.read_bytes(), original)

    def test_dangling_source_symlinks_are_not_silent_tracked_deletions(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            setup_fixture(repo)
            source = repo / "source.txt"
            source.unlink()
            deleted = self.run_cli("snapshot", "--repo", repo)
            self.assertEqual(deleted.returncode, 0, deleted.stdout)
            for target in ("missing-target-a", "missing-target-b"):
                with self.subTest(target=target):
                    source.symlink_to(target)
                    try:
                        result = self.run_cli("snapshot", "--repo", repo)
                        self.assertEqual(result.returncode, 1, result.stdout)
                        self.assertIn("source symlinks", result.stdout)
                    finally:
                        source.unlink()

    def test_privacy_check_covers_native_logs_and_terminal_recordings(self):
        with tempfile.TemporaryDirectory() as name:
            repo = Path(name)
            (repo / "scripts").mkdir()
            checker = repo / "scripts/check_repository.py"
            checker.write_bytes((PROJECT / "scripts/check_repository.py").read_bytes())
            (repo / "third_party").mkdir()
            (repo / "third_party/source-manifest.json").write_text('{"sources": []}')
            for suffix in (".txt", ".cast"):
                with self.subTest(suffix=suffix):
                    artifact = repo / ("native-evidence" + suffix)
                    artifact.write_text("Synthetic sensitive fixture: " + "/" + "Users/" + "fixture-account/" + "private.txt\n")
                    bad = subprocess.run([sys.executable, str(checker)], capture_output=True, text=True)
                    self.assertEqual(bad.returncode, 1, bad.stdout)
                    self.assertIn("private-path/credential pattern", bad.stdout)
                    artifact.write_text("Sanitized native fixture, no personal path.\n")
                    good = subprocess.run([sys.executable, str(checker)], capture_output=True, text=True)
                    self.assertEqual(good.returncode, 0, good.stdout)
                    artifact.unlink()
