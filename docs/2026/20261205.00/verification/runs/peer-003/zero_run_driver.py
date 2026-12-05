"""Actual copied native quality runner: zero-selection sensitivity/control."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path.cwd()
out = root / 'docs/2026/20261205.00/verification/runs/peer-003'
observed = []
with tempfile.TemporaryDirectory(prefix='flywheel-peer-zero-') as name:
    owned = Path(name)
    (owned / 'scripts').mkdir()
    (owned / 'tests').mkdir()
    (owned / 'scripts/run_checks.py').write_bytes((root / 'scripts/run_checks.py').read_bytes())
    for kind in ('zero-selection', 'nonzero-control'):
        if kind == 'nonzero-control':
            (owned / 'tests/test_observation.py').write_text('import unittest\nclass Observed(unittest.TestCase):\n def test_explicit_observation(self):\n  self.assertEqual(2 + 2, 4)\n')
        p = subprocess.run([sys.executable, str(owned / 'scripts/run_checks.py'), '--report', str(owned / 'quality.json')], capture_output=True, text=True)
        native = json.loads((owned / 'quality.json').read_text())
        ok = (p.returncode == 1 and native['executed'] == native['selected'] == 0 and native['pass'] is False) if kind == 'zero-selection' else (p.returncode == 0 and native['executed'] == native['selected'] == 1 and native['pass'] is True)
        row = {'case':kind,'command':['python3','<owned-fixture>/scripts/run_checks.py','--report','<owned-fixture>/quality.json'],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr.replace(str(owned),'<owned-fixture>'),'native_report':native,'pass':ok}
        observed.append(row)
        print(json.dumps(row),flush=True)
result = {'scope':'Actual unchanged quality-runner copy in owned isolated fixtures; sensitivity qualification, not consumer feature proof','assertions':observed,'executed':2,'pass':all(x['pass'] for x in observed),'owned_fixture_removed':not owned.exists()}
(out / 'zero-run-sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pass':result['pass'],'owned_fixture_removed':result['owned_fixture_removed']}))
raise SystemExit(0 if result['pass'] and result['owned_fixture_removed'] else 1)
