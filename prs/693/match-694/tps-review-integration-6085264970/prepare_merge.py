"""Prepare a normal uncommitted merge and preserve the existing local MATCH edits."""
from pathlib import Path
import hashlib
import json
import subprocess

REPO = Path('/Users/adelmann/git/opalx-match')
OUT = Path(__file__).resolve().parent
state = json.loads((OUT / 'state.json').read_text())
target = state['target']
def git(*args):
    return subprocess.check_output(['git', *args], cwd=REPO, text=True).strip()
assert git('rev-parse', 'HEAD') == state['base']
assert git('rev-parse', 'FETCH_HEAD') == target
commits = git('rev-list', '--reverse', 'HEAD..' + target).splitlines()
assert len(commits) == 4
local = json.loads((OUT / 'match-before-sha256.json').read_text())
for name, digest in local.items():
    assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
assert subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=REPO).returncode == 0
cmake = 'unit_tests/Algorithms/CMakeLists.txt'
original = (REPO / cmake).read_bytes()
base = subprocess.check_output(['git', 'show', 'HEAD:' + cmake], cwd=REPO)
# Only this overlapping file is parked, with its verified bytes/patch already backed up.
(REPO / cmake).write_bytes(base)
result = subprocess.run(['git', 'merge', '--no-commit', '--no-ff', target], cwd=REPO,
                        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(OUT / 'merge.log').write_text(result.stdout)
if result.returncode:
    active = subprocess.run(['git', 'rev-parse', '--verify', 'MERGE_HEAD'], cwd=REPO,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if not active and (REPO / cmake).read_bytes() == base:
        (REPO / cmake).write_bytes(original)
    raise RuntimeError('Inspect merge before proceeding: ' + result.stdout)
subprocess.run(['git', 'apply', '--check', str(OUT / 'cmake-local-before.patch')], cwd=REPO, check=True)
subprocess.run(['git', 'apply', str(OUT / 'cmake-local-before.patch')], cwd=REPO, check=True)
old = b'OrbitThreaderTest.SharedOwnersInvalidateOnAppendAfterCopyAssignmentMergeAndSwap)'
new = b'OrbitThreaderTest.SharedOwnersInvalidateOnAppendAfterCopyAssignmentMergeAndSwap:OrbitThreaderTest.SharedBeamlinePassesKeepIndependentOwnerSnapshots)'
assert original.count(old) == 1
expected = original.replace(old, new)
assert (REPO / cmake).read_bytes() == expected
for name, digest in local.items():
    if name != cmake:
        assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
assert git('rev-parse', 'MERGE_HEAD') == target
assert git('rev-parse', 'HEAD') == state['base']
state.update(status='merge prepared; original MATCH edits restored', commits=commits,
             match_local_preserved=True, expected_cmake_sha256=hashlib.sha256(expected).hexdigest())
(OUT / 'state.json').write_text(json.dumps(state, indent=2) + '\n')
print(result.stdout.strip())
print('All original local changes preserved; merge remains uncommitted.')
