"""Independent source-symlink negative control; owned fixtures only."""
import json
import pathlib
import subprocess
import sys
import tempfile

root = pathlib.Path.cwd()
cli = root / 'scripts/flywheel.py'
def run(repo, *args):
    p = subprocess.run([sys.executable, str(cli), *args, '--repo', str(repo)], capture_output=True, text=True)
    print(json.dumps({'command': ['flywheel', *args, '--repo', '<owned-fixture>'], 'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}))
    return p

with tempfile.TemporaryDirectory(prefix='flywheel-peer-') as temp:
    repo = pathlib.Path(temp)
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    (repo / 'source.txt').write_text('tracked source\n')
    subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(repo), '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture'], check=True)
    (repo / 'source.txt').unlink()
    deleted = run(repo, 'snapshot')
    (repo / 'source.txt').symlink_to('missing-target-a')
    dangling_a = run(repo, 'snapshot')
    (repo / 'source.txt').unlink()
    (repo / 'source.txt').symlink_to('missing-target-b')
    dangling_b = run(repo, 'snapshot')
    result = {'expected': 'Both dangling symlink snapshots reject; source symlinks require an adapter.', 'actual_exits': [dangling_a.returncode, dangling_b.returncode], 'deletion_and_different_dangling_links_collide': deleted.stdout == dangling_a.stdout == dangling_b.stdout, 'fixture_deleted_after_context': True}
    print(json.dumps(result, indent=2))
print('Owned temporary repository cleaned; this recording survives in the assigned dossier.')
