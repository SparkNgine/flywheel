"""Non-author actual CLI consumer. Synthetic records challenge metadata only."""
import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT = Path.cwd()
CLI = ROOT / 'scripts/flywheel.py'
REC = ROOT / 'scripts/record_terminal.py'
sys.path.insert(0, str(ROOT / 'tests'))
from fixture import setup_fixture

parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
OUT = args.out
OUT.mkdir(parents=True, exist_ok=True)
checks, actions, effects, controls = [], [], [], []
started = dt.datetime.now(dt.timezone.utc).isoformat()
owned = []

def sha(data):
    return hashlib.sha256(data).hexdigest()

def dump(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')

def check(name, ok, details=None):
    row = {'assertion': name, 'pass': bool(ok), 'details': details}
    checks.append(row)
    print(json.dumps(row), flush=True)

def safe(value):
    value = str(value).replace(str(ROOT), '<checkout>')
    for path in owned:
        value = value.replace(str(path), '<owned-fixture>')
    return value

def call(command, label, cwd=None):
    result = subprocess.run([str(x) for x in command], cwd=cwd, capture_output=True, text=True)
    row = {'label': label, 'command': [safe(x) for x in command], 'exit': result.returncode, 'stdout': safe(result.stdout), 'stderr': safe(result.stderr)}
    actions.append(row)
    print(json.dumps(row), flush=True)
    return result

def cli(repo, *cmd):
    return call([sys.executable, CLI, *cmd, '--repo', repo], '/'.join(str(x) for x in cmd[:1]))

def git(repo, *cmd):
    p = subprocess.run(['git', '-C', str(repo), *cmd], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError('owned git setup failed')

def files(repo):
    return {str(p.relative_to(repo)): sha(p.read_bytes()) for p in repo.rglob('*') if p.is_file() and '.git' not in p.relative_to(repo).parts}

def snap(repo):
    result = cli(repo, 'snapshot')
    check('snapshot native exit', result.returncode == 0)
    return json.loads(result.stdout) if result.returncode == 0 else {}

observed = json.loads(call([sys.executable, CLI, 'snapshot'], 'doctor/candidate').stdout)
accepted = json.loads((ROOT / 'docs/2026/20261205.00/verification/plan.json').read_text())
check('actual candidate matches accepted plan', all(observed.get(k) == accepted['candidate'][k] for k in observed))
dump(OUT / 'identity.json', {'candidate': accepted['candidate'], 'observed': observed, 'plan_sha256': sha((ROOT / 'docs/2026/20261205.00/verification/plan.json').read_bytes()), 'recipe_sha256': sha((ROOT / accepted['scenarios'][0]['recipe']['path']).read_bytes()), 'environment': accepted['scenarios'][0]['environment'], 'actual_tools': {'python': platform.python_version(), 'os': platform.system(), 'git': subprocess.check_output(['git', '--version'], text=True).strip()}, 'driver_sha256': sha(Path(__file__).read_bytes()), 'setup_fixture_sha256': sha((ROOT / 'tests/fixture.py').read_bytes()), 'scope': 'Actual local CLI; synthetic validation records are not product proof.'})

for command in (['--help'], ['--version'], ['init', '--help'], ['snapshot', '--help'], ['gate', '--help']):
    p = call([sys.executable, CLI, *command], 'help/version')
    check('public help/version succeeds: ' + ' '.join(command), p.returncode == 0 and bool(p.stdout.strip()))
p = call([sys.executable, CLI, 'unknown'], 'invalid-command')
check('unknown command rejected without traceback', p.returncode != 0 and 'invalid choice' in p.stderr and 'Traceback' not in p.stderr)

with tempfile.TemporaryDirectory(prefix='flywheel-peer-') as temp:
    base = Path(temp)
    owned.append(base)
    initrepo = base / 'init'
    initrepo.mkdir()
    git(initrepo, 'init', '-q')
    (initrepo / 'sentinel.txt').write_text('unrelated bytes remain\n')
    p = cli(initrepo, 'init')
    check('init succeeds but is not qualified', p.returncode == 0 and json.loads(p.stdout)['status'] == 'initialized-not-qualified')
    copied = json.loads(p.stdout)['files']
    mapping = {'ENGINEERING_OVERLORD.md': 'ENGINEERING_OVERLORD.md', 'docs/testing/FEATURES.md': 'templates/FEATURES.md', 'docs/testing/CHECKLIST.md': 'templates/CHECKLIST.md', '.agents/skills/flywheel-verify/SKILL.md': 'skills/flywheel-verify/SKILL.md'}
    check('init exactly four documented files with original bytes', set(copied) == set(mapping) and all((initrepo / x).read_bytes() == (ROOT / y).read_bytes() for x, y in mapping.items()))
    check('init preserves unrelated sentinel', (initrepo / 'sentinel.txt').read_text() == 'unrelated bytes remain\n')
    check('init does not configure native instructions', not any((initrepo / x).exists() for x in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md')))
    effects.append({'fixture': 'initialized repository', 'files': files(initrepo), 'copied_policy_loaded_at_actual_path': 'ENGINEERING_OVERLORD.md', 'copied_skill_loaded_at_actual_path': '.agents/skills/flywheel-verify/SKILL.md'})
    # Consume the copied policy/skill, not an imagined native installation.
    policy = (initrepo / 'ENGINEERING_OVERLORD.md').read_text()
    skill = (initrepo / '.agents/skills/flywheel-verify/SKILL.md').read_text()
    check('copied policy retains five-step role/evidence/production contract', all(s in policy for s in ('### 1.', '### 2.', '### 3.', '### 4.', '### 5.', 'non-builder', 'cross-harness', 'terminal recording', 'human approves')))
    check('copied skill directs non-author recipe/error handoff', all(s in skill for s in ('If you authored any implementation', 'Launch/Doctor/Drive/Evidence/Cleanup', 'Return reproducible defects', 'Missing required access/evidence stays blocked')))
    before = files(initrepo)
    p = cli(initrepo, 'init')
    check('repeat init rejects and preserves every existing byte', p.returncode != 0 and 'overwrite' in p.stdout and before == files(initrepo))
    conflict = base / 'conflict'
    conflict.mkdir()
    git(conflict, 'init', '-q')
    (conflict / 'docs/testing').mkdir(parents=True)
    (conflict / 'docs/testing/FEATURES.md').write_text('preexisting inventory\n')
    before = files(conflict)
    p = cli(conflict, 'init')
    check('preexisting inventory rejects without partial writes', p.returncode != 0 and 'overwrite' in p.stdout and before == files(conflict))
    syminit = base / 'git-link'
    syminit.mkdir()
    git(syminit, 'init', '-q')
    (syminit / '.agents').symlink_to(syminit / '.git', target_is_directory=True)
    p = cli(syminit, 'init')
    check('LEARN-GIT-PATH rejects resolved git-internal initializer target', p.returncode != 0 and 'git internals' in p.stdout and not (syminit / 'ENGINEERING_OVERLORD.md').exists())
    controls.append({'id': 'LEARN-GIT-PATH', 'known_bad_rejected': p.returncode != 0 and 'git internals' in p.stdout, 'control': 'ordinary init succeeded with exact effect readback'})
    git(initrepo, 'add', '.')
    git(initrepo, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'owned baseline')
    (initrepo / '.gitignore').write_text('ignored.txt\n')
    baseline = snap(initrepo)
    check('snapshot deterministic', snap(initrepo) == baseline)
    (initrepo / 'ignored.txt').write_text('not a source input\n')
    check('ignored file does not alter source identity', snap(initrepo) == baseline)
    evidence = initrepo / 'docs/2026/20261205.00/verification/proof.txt'
    evidence.parent.mkdir(parents=True)
    evidence.write_text('dossier-only evidence\n')
    check('dossier does not cause circular source identity', snap(initrepo) == baseline)
    (initrepo / 'sentinel.txt').write_text('changed actual source bytes\n')
    check('content changes invalidate source', snap(initrepo) != baseline)
    (initrepo / 'sentinel.txt').write_text('unrelated bytes remain\n')
    (initrepo / 'new-source.txt').write_text('new nonignored input\n')
    check('untracked additions invalidate source', snap(initrepo) != baseline)
    (initrepo / 'new-source.txt').unlink()
    original_mode = (initrepo / 'sentinel.txt').stat().st_mode & 0o777
    (initrepo / 'sentinel.txt').chmod(original_mode ^ 0o100)
    check('mode changes invalidate source', snap(initrepo) != baseline)
    (initrepo / 'sentinel.txt').chmod(original_mode)
    (initrepo / 'sentinel.txt').unlink()
    check('tracked deletion invalidates source', snap(initrepo) != baseline)
    (initrepo / 'sentinel.txt').symlink_to('missing-internal-target')
    p = cli(initrepo, 'snapshot')
    check('dangling source symlink rejects rather than hashes deletion', p.returncode != 0 and 'source symlinks' in p.stdout)
    controls.append({'id': 'LEARN-DANGLING-SYMLINK', 'known_bad_rejected': p.returncode != 0 and 'source symlinks' in p.stdout, 'control': 'ordinary source snapshots succeeded; tracked deletion changed hash'})
    (initrepo / 'sentinel.txt').unlink()
    (initrepo / 'sentinel.txt').symlink_to('second-missing-target')
    p = cli(initrepo, 'snapshot')
    check('second dangling destination independently rejects for intended reason', p.returncode != 0 and 'source symlinks' in p.stdout)
    (initrepo / 'sentinel.txt').unlink()
    (initrepo / 'sentinel.txt').symlink_to('.gitignore')
    p = cli(initrepo, 'snapshot')
    check('existing in-repository source symlink also rejects', p.returncode != 0 and 'source symlinks' in p.stdout)
    (initrepo / 'sentinel.txt').unlink()
    (initrepo / 'sentinel.txt').write_text('unrelated bytes remain\n')
    check('restored source recovers original identity', snap(initrepo) == baseline)
    effects.append({'fixture': 'snapshot repository', 'restored': snap(initrepo), 'baseline': baseline, 'restored_sentinel_sha256': sha((initrepo / 'sentinel.txt').read_bytes())})

    gate_repo = base / 'synthetic-gate'
    gate_repo.mkdir()
    plan0, receipt0, pp, rp = setup_fixture(gate_repo)
    dossier = pp.parent
    baseline_files = {p: p.read_bytes() for p in gate_repo.rglob('*') if p.is_file() and '.git' not in p.relative_to(gate_repo).parts}
    def gate(stage='verification', approval=False):
        cmd = ['gate', '--plan', pp.relative_to(gate_repo), '--receipt', rp.relative_to(gate_repo), '--stage', stage]
        if approval:
            cmd += ['--approval', (dossier / 'approval.json').relative_to(gate_repo)]
        return cli(gate_repo, *cmd)
    def restore():
        for p in gate_repo.rglob('*'):
            if p.is_file() and '.git' not in p.relative_to(gate_repo).parts and p not in baseline_files:
                p.unlink()
        for p, data in baseline_files.items():
            p.write_bytes(data)
        return copy.deepcopy(plan0), copy.deepcopy(receipt0)
    def save(plan, receipt, bind=False, resnapshot=False):
        if resnapshot:
            plan['candidate'].update(snap(gate_repo))
        dump(pp, plan)
        if bind:
            h = sha(pp.read_bytes())
            receipt['candidate'] = plan['candidate']
            receipt['plan_sha256'] = h
            for run in receipt['runs']:
                run['candidate'] = plan['candidate']
                run['plan_sha256'] = h
            for duty in ('outside_review', 'final_verification'):
                if duty in receipt:
                    receipt[duty]['candidate'] = plan['candidate']
                    receipt[duty]['plan_sha256'] = h
        dump(rp, receipt)
    p = gate()
    check('synthetic consistent metadata accepted with explicit trust limitation', p.returncode == 0 and 'metadata integrity only' in p.stdout)
    cases = [
        ('missing cross harness', lambda p,r: r['runs'].pop(), 'cross-harness'),
        ('author-as-verifier', lambda p,r: r['executors'][0].update(id='builder'), 'non-author'),
        ('shared author context', lambda p,r: r['executors'][0].update(context_id='build-context'), 'non-author context'),
        ('missing capability', lambda p,r: r['executors'][0].update(capabilities=['unrelated']), 'lacks required capability'),
        ('zero native count', lambda p,r: r['runs'][0].update(test_count=0), 'executed checks'),
        ('native failure', lambda p,r: r['runs'][0].update(native_exit_code=7), 'native execution failed'),
        ('required blocked verdict', lambda p,r: r['runs'][0].update(verdict='blocked'), 'not passing'),
        ('stale run candidate', lambda p,r: r['runs'][0].update(candidate={}), 'stale run identity'),
        ('stale recipe', lambda p,r: r['runs'][0].update(recipe_sha256='0'*64), 'stale recipe'),
        ('stale environment', lambda p,r: r['runs'][0].update(environment={}), 'environment mismatch'),
        ('missing recording', lambda p,r: r['runs'][0].update(evidence=[x for x in r['runs'][0]['evidence'] if x['kind'] != 'recording']), 'recording'),
        ('missing effect readback', lambda p,r: r['runs'][0].update(evidence=[x for x in r['runs'][0]['evidence'] if x['kind'] != 'effect-readback']), 'effects/cleanup'),
        ('missing cleanup artifact', lambda p,r: r['runs'][0].update(evidence=[x for x in r['runs'][0]['evidence'] if x['kind'] != 'cleanup']), 'effects/cleanup'),
        ('missing action log', lambda p,r: r['runs'][0].update(evidence=[x for x in r['runs'][0]['evidence'] if x['kind'] != 'action-log']), 'actions/native'),
        ('missing native report', lambda p,r: r['runs'][0].update(evidence=[x for x in r['runs'][0]['evidence'] if x['kind'] != 'native-report']), 'actions/native'),
        ('missing sensitivity', lambda p,r: r['runs'][0]['sensitivity'].update(known_bad_rejected=False), 'defect rejection'),
        ('missing outside review', lambda p,r: r.pop('outside_review'), 'outside_review'),
        ('missing distinct final verdict', lambda p,r: r.pop('final_verification'), 'final_verification'),
        ('unresolved blocking finding', lambda p,r: r['findings'].append({'id':'BUG','blocking':True,'disposition':'open'}), 'unresolved blocking'),
        ('escaping artifact', lambda p,r: r['runs'][0]['evidence'][0].update(path='../outside.txt'), 'inside repository'),
    ]
    for name, mutation, reason in cases:
        plan, receipt = restore()
        mutation(plan, receipt)
        save(plan, receipt)
        p = gate()
        ok = p.returncode != 0 and reason in p.stdout and 'Traceback' not in p.stderr
        check('gate intended rejection: ' + name, ok)
        controls.append({'id': name, 'known_bad_rejected': ok, 'reason': reason})
    for field, value in (('feature_ids', []), ('check_ids', []), ('required', False)):
        plan, receipt = restore()
        plan['scenarios'][0][field] = value
        save(plan, receipt, bind=True)
        p = gate()
        check('required inventory rejects ' + field, p.returncode != 0 and 'entire feature/check inventory' in p.stdout)
    for name, op, reason in (
        ('source', lambda: (gate_repo / 'source.txt').write_text('actual source mutation\n'), 'source identity is stale'),
        ('artifact tamper', lambda: (dossier / 'action-log.txt').write_text('tampered\n'), 'digest mismatch'),
        ('artifact missing', lambda: (dossier / 'effect-readback.txt').unlink(), 'missing artifact'),
        ('changed accepted plan', lambda: dump(pp, {**plan0, 'production_environment': 'changed'}), 'plan identity is stale'),
    ):
        restore()
        op()
        p = gate()
        check('gate intended rejection: ' + name, p.returncode != 0 and reason in p.stdout)
    for label, content, reason in (
        ('malformed row', '- [ ] FEAT-lowercase: must not vanish\n', 'malformed Markdown inventory row'),
        ('duplicate row', '- [ ] FEAT-CLI: duplicate\n', 'duplicate Markdown inventory IDs'),
        ('empty inventory', '', 'empty Markdown inventory'),
    ):
        plan, receipt = restore()
        path = gate_repo / 'features.md'
        path.write_text((path.read_text() if label != 'empty inventory' else '') + content)
        plan['features']['sha256'] = sha(path.read_bytes())
        save(plan, receipt, bind=True, resnapshot=True)
        p = gate()
        expected = reason if label != 'empty inventory' else 'empty artifact'
        ok = p.returncode != 0 and expected in p.stdout
        check('inventory negative control: ' + label, ok)
        if label == 'malformed row':
            controls.append({'id': 'LEARN-INVENTORY-FORMAT', 'known_bad_rejected': ok, 'reason': expected})
    plan, receipt = restore()
    plan['one_way_doors'] = [{'id':'PAY-1','kind':'payment','scope':'synthetic fixture only','scenario_ids':['cli']}]
    save(plan, receipt, bind=True)
    p = gate()
    check('unsandboxed payment plan rejects before approval', p.returncode != 0 and 'sandbox/test-mode' in p.stdout)
    plan, receipt = restore()
    p = gate(stage='production')
    check('production stage rejects missing approval', p.returncode != 0 and 'human exact-artifact production approval' in p.stdout)
    approval0 = {'actor_type':'human','actor_id':'synthetic-human-owner','decision':'approve','candidate':plan['candidate'],'plan_sha256':sha(pp.read_bytes()),'receipt_sha256':sha(rp.read_bytes()),'environment':plan['production_environment'],'one_way_doors':[],'approved_at':dt.datetime.now(dt.timezone.utc).isoformat()}
    dump(dossier / 'approval.json', approval0)
    p = gate(stage='production', approval=True)
    check('synthetic approval consistency accepted, not actual authority', p.returncode == 0 and 'metadata integrity only' in p.stdout)
    for field, bad, reason in (('actor_type','agent','identify a human'),('actor_id','peer','impersonate human'),('candidate',{},'absent/stale'),('plan_sha256','0'*64,'plan/receipt'),('receipt_sha256','0'*64,'plan/receipt'),('environment','other','environment mismatch'),('one_way_doors',[{'id':'unauthorized'}],'exact one-way')):
        dump(dossier / 'approval.json', {**approval0, field:bad})
        p = gate(stage='production', approval=True)
        check('production rejects stale/unbound ' + field, p.returncode != 0 and reason in p.stdout)
    restore()
    p = gate()
    check('restored consistent synthetic metadata passes', p.returncode == 0)
    effects.append({'fixture': 'synthetic gate', 'metadata_pass_scope': 'consistency only; actors/native artifacts were explicitly invented validator inputs', 'restored_file_hashes': {str(p.relative_to(gate_repo)): sha(p.read_bytes()) for p in baseline_files}})

    privacy = base / 'privacy-checker'
    (privacy / 'scripts').mkdir(parents=True)
    (privacy / 'scripts/check_repository.py').write_bytes((ROOT / 'scripts/check_repository.py').read_bytes())
    (privacy / 'third_party').mkdir()
    (privacy / 'third_party/source-manifest.json').write_text('{"sources": []}\n')
    privacy_cases = []
    for suffix in ('.txt', '.cast'):
        evidence_path = privacy / ('retained-native-evidence' + suffix)
        synthetic_path = '/' + 'Users/' + 'synthetic-fixture/' + 'private-file.txt'
        evidence_path.write_text('Controlled detector input: ' + synthetic_path + '\n')
        p = call([sys.executable, privacy / 'scripts/check_repository.py'], 'privacy/known-bad-' + suffix)
        ok = p.returncode != 0 and 'private-path/credential pattern' in p.stdout and evidence_path.name in p.stdout
        check('LEARN-EVIDENCE-PRIVACY rejects native ' + suffix + ' path leak', ok)
        evidence_path.write_text('Sanitized controlled native evidence.\n')
        p = call([sys.executable, privacy / 'scripts/check_repository.py'], 'privacy/restored-control-' + suffix)
        check('privacy sanitized native ' + suffix + ' control passes', p.returncode == 0)
        privacy_cases.append(ok and p.returncode == 0)
        effects.append({'fixture':'native evidence privacy ' + suffix,'detector_bad_rejected':ok,'sanitized_file_sha256':sha(evidence_path.read_bytes()),'sanitized_control_exit':p.returncode})
        evidence_path.unlink()
    controls.append({'id':'LEARN-EVIDENCE-PRIVACY','known_bad_rejected':all(privacy_cases),'scope':'Actual checker command on owned synthetic .txt/.cast fixtures, then sanitized controls; no sensitive value captured in evidence.'})

    helpcast = OUT / 'help-command.cast'
    p = call([sys.executable, REC, '--output', helpcast, '--', sys.executable, CLI, '--help'], 'record/actual-help')
    rows = [json.loads(x) for x in helpcast.read_text().splitlines()]
    check('recording captures real help events', p.returncode == 0 and rows[0]['version'] == 2 and any('snapshot' in x[2] for x in rows[1:]))
    nonzero = OUT / 'nonzero-command.cast'
    command = [sys.executable, REC, '--output', nonzero, '--', sys.executable, '-c', "print('actual independent nonzero output'); raise SystemExit(7)"]
    p = call(command, 'record/actual-nonzero')
    before = nonzero.read_bytes()
    check('recording preserves actual nonzero exit/output', p.returncode == 7 and b'actual independent nonzero output' in before)
    p = call(command, 'record/refuse-overwrite')
    check('recording refuses overwrite without changing bytes', p.returncode != 0 and nonzero.read_bytes() == before)
    effects.append({'fixture':'recording helper','help_cast_sha256':sha(helpcast.read_bytes()),'nonzero_cast_sha256':sha(nonzero.read_bytes()),'actual_nonzero_exit':7,'overwrite_bytes_preserved':nonzero.read_bytes()==before})

check('owned temporary repositories removed', not base.exists())
dump(OUT / 'action-log.json', {'started_at': started, 'actions': actions})
dump(OUT / 'effect-readback.json', effects)
dump(OUT / 'sensitivity.json', {'controls': controls, 'all_observed_controls_reject_for_intended_reason': all(x['known_bad_rejected'] for x in controls)})
dump(OUT / 'cleanup.json', {'owned_fixture_root_removed': not base.exists(), 'no_global_services_or_installs': True, 'no_external_actions': True, 'proof_readback': {p.name: {'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in OUT.iterdir() if p.is_file()}})
report = {'started_at':started,'finished_at':dt.datetime.now(dt.timezone.utc).isoformat(),'scope':'actual local CLI consumer with explicit assertions, not self-tests; gate metadata fixtures are synthetic','executed':len(checks),'passed':sum(x['pass'] for x in checks),'failed':sum(not x['pass'] for x in checks),'assertions':checks,'pass':all(x['pass'] for x in checks)}
dump(OUT / 'consumer-report.json', report)
print(json.dumps({k:v for k,v in report.items() if k!='assertions'},indent=2),flush=True)
raise SystemExit(0 if report['pass'] else 1)
