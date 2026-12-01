"""Collect fresh publication checks without overwriting CTest's archived log."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-match')
inventory = json.loads((OUT / 'ctest-inventory.json').read_text())
log = re.sub(r'\x1b\[[0-9;]*m', '', (OUT / 'all-tests.log').read_text())
assert len(inventory['tests']) == 191
assert '100% tests passed, 0 tests failed out of 191' in log
mpi = [t['name'] for t in inventory['tests'] if '-n' in t['command']
       and int(t['command'][t['command'].index('-n') + 1]) > 1]
assert len(mpi) == 16
for name, digest in json.loads((OUT / 'tested-source-sha256.json').read_text()).items():
    assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
warnings = re.findall(r'^.*warning:.*$', (OUT / 'build-fixed.log').read_text(), re.MULTILINE)
assert not warnings, warnings
assert (REPO / 'build_openmp/tps-doxygen-warnings.log').stat().st_size == 0
shutil.copyfile(REPO / 'build_openmp/Testing/Temporary/LastTest.log', OUT / 'LastTest.log')
shutil.copyfile(REPO / 'build_openmp/tps-doxygen-warnings.log', OUT / 'tps-doxygen-warnings.log')
skips = sorted(set(re.findall(r'\[  SKIPPED \] ([A-Za-z][\w.]+) \(', log)))
names = ['CellIndicesUseTheInterpolationUpperEndpointConvention',
         'GridCrossingsRecoverAccurateRkTransportWithoutChangingFieldSupport',
         'SmoothCellAndBorisStepsRemainBitwiseUnchanged',
         'FiniteDifferenceRaysResolveInternalGridCrossings', 'ReverseTransportAndMpiRanksAgree']
for name in names:
    assert 'CyclotronMapCellsTest.' + name in log
    assert not any(name in skipped for skipped in skips)
result = dict(validation_date='2026-11-29', ctest_targets=191, passed=191, failed=0,
              seconds=float(re.search(r'Total Test time \(real\) =\s*([\d.]+)', log)[1]),
              multi_rank_targets=mpi, conditional_skips=skips,
              compiler_warnings=0, tps_doxygen_warnings=0,
              grid_regression_cases=5, grid_regression_ranks=[1, 2],
              tested_source_snapshot_unchanged=True,
              cache_correction='Removed stale FETCHCONTENT_SOURCE_DIR_KOKKOSKERNELS override; used declared dependency fetch.',
              native_results_date='2026-11-27', native_results='Prior native OPALX runs; not rerun for this publication.')
(OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
