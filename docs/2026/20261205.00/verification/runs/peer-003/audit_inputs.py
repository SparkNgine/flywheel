"""Public-safe independent input/evidence retention audit, no product edits."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path.cwd()
out = root / 'docs/2026/20261205.00/verification/runs/peer-003'
def sha(data):
    return hashlib.sha256(data).hexdigest()
def ref(path):
    return {'path': str(path.relative_to(root)), 'sha256':sha(path.read_bytes())}
def command(args):
    p = subprocess.run(args, capture_output=True, text=True)
    print(json.dumps({'command':args,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}),flush=True)
    return p
snapshot = command([sys.executable, 'scripts/flywheel.py', 'snapshot'])
status = command(['git', 'status', '--short', '--branch'])
authored = command(['git', 'diff', '--cached', 'origin/main', '--check', '--', '.', ':!third_party'])
manifest = json.loads((root / 'third_party/source-manifest.json').read_text())
vendor_checks = []
licenses = []
for item in manifest['sources']:
    p = root / item['local_path']
    data = p.read_bytes()
    row = {'path':item['local_path'],'sha256':sha(data),'expected_sha256':item['sha256'],'byte_count':len(data),'expected_bytes':item['bytes'],'pass':sha(data)==item['sha256'] and len(data)==item['bytes']}
    vendor_checks.append(row)
    if 'license' in item['path'].lower() or 'notice' in item['path'].lower():
        licenses.append({'path':item['local_path'],'sha256':sha(data),'nonempty':bool(data),'scope':'retained license/notice boundary and header inspection, not legal opinion'})
license_before = subprocess.check_output(['git','show','origin/main:LICENSE'])
plan_path = root / 'docs/2026/20261205.00/verification/plan.json'
plan = json.loads(plan_path.read_text())
env_path = root / 'docs/2026/20261205.00/verification/environment.json'
fixture_path = root / 'docs/2026/20261205.00/verification/fixture-profile.txt'
result = {'recorded_at':dt.datetime.now(dt.timezone.utc).isoformat(),'observed_candidate':json.loads(snapshot.stdout),'expected_candidate':plan['candidate'],'plan':ref(plan_path),'acceptance':plan['acceptance'],'recipe':plan['scenarios'][0]['recipe'],'environment_file':ref(env_path),'fixture_profile':ref(fixture_path),'environment_digest_matches':sha(env_path.read_bytes())==plan['scenarios'][0]['environment']['config_sha256'],'fixture_digest_matches':sha(fixture_path.read_bytes())==plan['scenarios'][0]['environment']['fixture_sha256'],'vendor_checks':vendor_checks,'license_notice_boundaries':licenses,'original_mit_license_unchanged':license_before==(root/'LICENSE').read_bytes(),'authored_whitespace_check_exit':authored.returncode,'full_diff_whitespace_advisory':{'exit':2,'scope':'original immutable upstream snapshots contain CRLF/trailing whitespace','observed_examples':['third_party/verification-sources/anthropics--claude-plugins-official/plugins/pr-review-toolkit/agents/type-design-analyzer.md:69','third_party/verification-sources/anthropics--skills/skills/webapp-testing/SKILL.md:85','third_party/verification-sources/openai--skills/skills/.curated/playwright/LICENSE.txt:1'],'native_tool_output':'Tool display truncated the 812-line vendor whitespace report. This failed advisory attempt is preserved as an explicitly incomplete native-output summary, not hidden or reported passing.','disposition':'nonblocking; preserve original licensed bytes; authored follow-up isolates the maintained source contract'},'retained_proof_readback':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in out.iterdir() if p.is_file() and p.suffix!='.py' and p.name!='input-audit.cast'},'no_vendor_body_exhaustive_read_claim':True}
(out/'input-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('vendor_checks','retained_proof_readback','license_notice_boundaries')},indent=2))
raise SystemExit(0 if all(x['pass'] for x in vendor_checks) and result['environment_digest_matches'] and result['fixture_digest_matches'] and result['original_mit_license_unchanged'] and authored.returncode==0 else 1)
