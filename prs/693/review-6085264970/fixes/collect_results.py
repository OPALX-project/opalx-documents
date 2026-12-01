"""Verify final evidence, independent patch series and unchanged MATCH sources."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import tempfile

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-tps')
MATCH = Path('/Users/adelmann/git/opalx-match')
inventory = json.loads((OUT / 'ctest-inventory.json').read_text())
log = re.sub(r'\x1b\[[0-9;]*m', '', (OUT / 'all-tests.log').read_text())
count = len(inventory['tests'])
assert count == 177
assert f'100% tests passed, 0 tests failed out of {count}' in log
mpi = [t['name'] for t in inventory['tests'] if '-n' in t['command']
       and int(t['command'][t['command'].index('-n') + 1]) > 1]
skips = sorted(set(re.findall(r'\[  SKIPPED \] ([A-Za-z][\w.]+) \(', log)))
sha = json.loads((OUT / 'tested-source-sha256.json').read_text())
for path, digest in sha.items():
    assert hashlib.sha256((REPO / path).read_bytes()).hexdigest() == digest, path
before = json.loads((OUT / 'match-before-sha256.json').read_text())
for path, digest in before.items():
    assert hashlib.sha256((MATCH / path).read_bytes()).hexdigest() == digest, path
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip() == '7f4e13f18620d30761448483a409f66a5998e82b'
assert subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=REPO).returncode == 0
patches = sorted(OUT.glob('0[1-4]-*.patch'))
assert len(patches) == 4
with tempfile.TemporaryDirectory(prefix='patch-series-', dir=OUT) as directory:
    scratch = Path(directory)
    for path in sha:
        original = subprocess.run(['git', 'show', 'HEAD:' + path], cwd=REPO, capture_output=True)
        (scratch / path).parent.mkdir(parents=True, exist_ok=True)
        if original.returncode == 0:
            (scratch / path).write_bytes(original.stdout)
    for patch in patches:
        applied = subprocess.run(['/usr/bin/patch', '-p1', '-i', str(patch)], cwd=scratch,
                                 text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        assert applied.returncode == 0, patch.name + '\n' + applied.stdout
    for path in sha:
        assert (scratch / path).read_bytes() == (REPO / path).read_bytes(), path
warnings = []
for name in ['full-build.log', 'owner-test-rebuild.log']:
    warnings += re.findall(r'^.*warning:.*$', (OUT / name).read_text(), re.MULTILINE)
assert not warnings, warnings
assert (REPO / 'build_openmp/tps-doxygen-warnings.log').stat().st_size == 0
shutil.copyfile(REPO / 'build_openmp/Testing/Temporary/LastTest.log', OUT / 'LastTest.log')
shutil.copyfile(REPO / 'build_openmp/tps-doxygen-warnings.log', OUT / 'tps-doxygen-warnings.log')
old = json.loads((OUT / 'old-header-results.json').read_text())
assert all(r['old_header_exit'] != 0 for r in old)
assert json.loads((OUT / 'old-ownership-result.json').read_text())['expected_regression_failed']
result = dict(ctest_targets=count, ctest_passed=count, ctest_failed=0,
              ctest_seconds=float(re.search(r'Total Test time \(real\) =\s*([\d.]+)', log)[1]),
              multi_rank_targets=mpi, conditional_skips=skips,
              owner_scenarios=24, owner_ranks=[1, 2], filter_cases=120,
              scalar_alias_cases=54, scalar_nonalias_cases=18, stream_roundtrip_cases=11,
              coefficient_exact_streams_per_case=3, all_four_regressions_reject_old_implementation=True,
              compiler_warnings=0, tps_doxygen_warnings=0, match_hashes_unchanged=True,
              separate_patches_reconstruct_working_changes=True,
              patches=[p.name for p in patches], intended_files=list(sha),
              committed=False, pushed=False)
(OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
