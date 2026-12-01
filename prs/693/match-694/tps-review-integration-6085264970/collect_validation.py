"""Check combined working-tree validation and preserve the original local MATCH patch."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-match')
state = json.loads((OUT / 'state.json').read_text())
inventory = json.loads((OUT / 'ctest-inventory.json').read_text())
log = re.sub(r'\x1b\[[0-9;]*m', '', (OUT / 'all-tests.log').read_text())
assert len(inventory['tests']) == 191
assert '100% tests passed, 0 tests failed out of 191' in log
mpi = [t['name'] for t in inventory['tests'] if '-n' in t['command']
       and int(t['command'][t['command'].index('-n') + 1]) > 1]
assert len(mpi) == 16
working = json.loads((OUT / 'tested-source-sha256.json').read_text())
for name, digest in working.items():
    assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
staged = json.loads((OUT / 'staged-source-sha256.json').read_text())
for name, digest in staged.items():
    assert hashlib.sha256(subprocess.check_output(['git', 'show', ':' + name], cwd=REPO)).hexdigest() == digest, name
before = json.loads((OUT / 'match-before-sha256.json').read_text())
for name, digest in before.items():
    if name == 'unit_tests/Algorithms/CMakeLists.txt':
        digest = state['expected_cmake_sha256']
    assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
normalize = lambda data: re.sub(rb'^index .*\n', b'', data, flags=re.MULTILINE)
assert normalize((OUT / 'match-before.patch').read_bytes()) == normalize(
    subprocess.check_output(['git', 'diff', '--binary'], cwd=REPO))
assert not re.findall(r'^.*warning:.*$', (OUT / 'full-build.log').read_text(), re.MULTILINE)
assert (REPO / 'build_openmp/tps-doxygen-warnings.log').stat().st_size == 0
shutil.copyfile(REPO / 'build_openmp/Testing/Temporary/LastTest.log', OUT / 'LastTest.log')
shutil.copyfile(REPO / 'build_openmp/tps-doxygen-warnings.log', OUT / 'tps-doxygen-warnings.log')
skips = sorted(set(re.findall(r'\[  SKIPPED \] ([A-Za-z][\w.]+) \(', log)))
result = dict(ctest_targets=191, passed=191, failed=0,
              seconds=float(re.search(r'Total Test time \(real\) =\s*([\d.]+)', log)[1]),
              multi_rank_targets=mpi, existing_conditional_skips=skips,
              compiler_warnings=0, tps_doxygen_warnings=0,
              validation_scope='Combined working tree: TPS integration plus the preserved, still-uncommitted MATCH grid-cell changes.',
              staged_integration_files=list(staged), working_source_snapshot_unchanged=True,
              original_match_local_patch_preserved=True, base=state['base'], merge_target=state['target'])
(OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
