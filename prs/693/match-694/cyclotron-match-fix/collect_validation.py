"""Collect cached inventory and preserved logs; never clobber CTest's LastTest.log."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

import h5py
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-match')
ROOT = Path('/Users/adelmann/git/rings/PSI-Injector2/match-zero-current')
inventory = json.loads((OUT / 'ctest-inventory.json').read_text())
mpi = [t['name'] for t in inventory['tests'] if '-n' in t['command']
       and int(t['command'][t['command'].index('-n') + 1]) > 1]
log = (OUT / 'all-tests-final-verbose.log').read_text()
log = re.sub(r'\x1b\[[0-9;]*m', '', log)
skips = sorted(set(re.findall(r'\[  SKIPPED \] ([A-Za-z][\w.]+) \(', log)))
assert len(inventory['tests']) == 188
assert '100% tests passed, 0 tests failed out of 188' in log
assert len(mpi) == 16
assert (REPO / 'build_openmp/tps-doxygen-warnings.log').stat().st_size == 0
for source, destination in [('build_openmp/Testing/Temporary/LastTest.log', 'LastTest-final.log'),
                            ('build_openmp/tps-doxygen-warnings.log', 'tps-doxygen-warnings.log')]:
    shutil.copyfile(REPO / source, OUT / destination)
changed = subprocess.check_output(['git', 'diff', '--name-only'], cwd=REPO, text=True).splitlines()
changed += ['unit_tests/Algorithms/TestCyclotronMapCells.cpp']
sha = {p: hashlib.sha256((REPO / p).read_bytes()).hexdigest() for p in changed}
(OUT / 'tested-source-sha256.json').write_text(json.dumps(sha, indent=2) + '\n')
cases = json.loads((OUT / 'after-resolution.json').read_text())
rows = [dict(case=r['case'], ranks=r['ranks'], dt_ps=r['dt'] * 1e12, fd_x_m=r['fd'],
             max_modulus_error=max(abs(x - 1) for x in r['moduli']),
             symplectic_residual=r['match']['symplectic_residual'],
             periodic_residual=r['match']['periodic_residual'], exit=r['exit']) for r in cases]
pd.DataFrame(rows).to_csv(OUT / 'acceptance.csv', index=False)
assert all(r['exit'] == 0 for r in rows)
for name in ['cof', 'matched']:
    assert (OUT / f'after-original-{name}.json').read_bytes() == (OUT / f'after-mpi2-{name}.json').read_bytes()
with h5py.File(ROOT / 'matched-distribution/track.h5') as f:
    assert list(f) == ['Step#0']
    s = f['Step#0']
    ids = s['id'][:]
    charge = float(s['q'][:].sum())
    assert len(ids) == len(np.unique(ids)) == 4096
    assert abs(charge - 1e-12) < 1e-26
    coordinates = np.column_stack([s[k][:] for k in ['x', 'px', 'y', 'py', 'z', 'pz']])
    assert np.isfinite(coordinates).all()
    distribution = dict(particles=len(ids), unique_ids=len(np.unique(ids)), charge_C=charge,
                        global_steps=int(s.attrs['GlobalTrackStep'][0]), time_s=float(s.attrs['TIME'][0]),
                        path_m=float(s.attrs['SPOS'][0]), rms_native_moving_frame=np.std(coordinates, axis=0).tolist(),
                        coordinate_order=['x', 'ux', 'y', 'uy', 'z', 'uz'],
                        sigma_z_prescribed_m=1e-3, sigma_uz_prescribed=1e-5, turns=1,
                        scope='Zero-current transverse 4D match; final common-time samples do not prove 6D equilibrium.')
result = dict(base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
              working_tree_uncommitted=True, ctest_targets=188, multi_rank_targets=len(mpi), multi_rank_names=mpi,
              new_gtest_cases=5, new_tests_on_ranks=[1, 2], existing_skipped_cases=skips,
              tps_doxygen_warnings=0, native_cases=rows, distribution=distribution)
(OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
