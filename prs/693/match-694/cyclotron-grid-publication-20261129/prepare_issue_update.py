"""Extend the issue status and validation without removing its existing restrictions."""
from pathlib import Path
import json

OUT = Path(__file__).resolve().parent
before = json.loads((OUT / 'issue-before.json').read_text())
state = json.loads((OUT / 'state.json').read_text())
validation = json.loads((OUT / 'result.json').read_text())
sha = state['commit']
body = before['body']
assert body.count('## Implementation status — 2026-11-27') == 1
body = body.replace('## Implementation status — 2026-11-27', '## Implementation status — 2026-11-29', 1)
old = next(line for line in body.splitlines() if line.startswith('- Latest TPS review/algebra fixes merged:'))
body = body.replace(old, '- Latest TPS review fixes merged: [eabe36ea9](https://github.com/OPALX-project/OPALX/commit/eabe36ea9865d013c0e569e796b1b8d5b41eb960), incorporating PR #693 through [8c30b1066](https://github.com/OPALX-project/OPALX/commit/8c30b1066514e6699ade102f682a9c0ef5021357): consistent beamline owner/pass snapshots, stored filter precision, scalar aliasing and stream separators. Earlier TPS/algebra fixes and PR #698 prerequisites are retained.', 1)
anchor = '\n**The initial implementation deals with exactly one fresh bunch'
assert body.count(anchor) == 1
body = body.replace(anchor, f'\n- Cyclotron field-map grid-event refinement and regression tests: [{sha[:12]}](https://github.com/OPALX-project/OPALX/commit/{sha}). Host RK4/DOP853 rays now resolve internal bilinear interpolation-cell crossings; the native 72 MeV zero-current COF → MATCH check succeeds with unchanged acceptance thresholds.\n' + anchor, 1)
anchor = '\n### Analytic 3D tensor foundation — implemented'
assert body.count(anchor) == 1
body = body.replace(anchor, '\n- [x] Cyclotron-map radial/angular interpolation-cell event refinement through the existing host ray subdivision mechanism, with independent fine-RK4, finite-difference, reverse-transport, bitwise compatibility and one/two-rank regression checks.\n' + anchor, 1)
old = '### Latest integrated validation — stable 6D modes/normalization commit'
assert body.count(old) == 1
body = body.replace(old, '### Previous integrated validation — stable 6D modes/normalization commit', 1)
section = f'''### Latest integrated validation — cyclotron grid fix and TPS review integration

- **{validation['passed']}/{validation['ctest_targets']} CTest targets passed**, including **all {len(validation['multi_rank_targets'])} multi-rank MPI targets**, in **{validation['seconds']:.2f} seconds** on **2026-11-29**, Release/OpenMP with Clang 21.1.8. Existing configured MPI launchers were used: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -V -j 8`.
- **Five new C++ regression cases passed on one and two ranks** via `TestCyclotronMapCells` / `TestCyclotronMapCellsMPI`: interpolation endpoint conventions; radial/angular grid crossings against independently refined uniform RK4; bitwise unchanged smooth-cell/Boris stepping; finite-difference map-column accuracy; and reverse transport/rank agreement. No OPAL input files are executed by these unit tests.
- All TPS review regressions, MATCH/MOMENTS, analytic 3D tensor, coordinate/kick, NS/Strang and stable 6D mode tests are included. **{len(validation['conditional_skips'])} existing conditional GTest cases skipped** (optional machine-map benchmark, two single-rank aggressive-sync cases, FFT decomposition, two pair-load-balancing cases and P3M parallel-only coverage); no new regression skipped.
- Fresh full build and TPS Doxygen passed with **zero compiler/Doxygen warnings**; formatting and diff checks passed. The published source is byte-identical to the tested snapshot. No numerical threshold was changed. CPU/OpenMP was checked locally; GPU hardware validation is not claimed.
- The local build cache had a stale Kokkos Kernels source override pointing to a deleted directory. Clearing that one override restored the normal declared dependency fetch; no project source or new dependency workaround was introduced.

### Cyclotron zero-current acceptance and native tracking

- Bilinear cyclotron field values are continuous at internal grid edges, but their derivatives need not be. Unresolved crossings gave nearby finite-difference rays different integration errors, despite tiny energy drift. RK4/DOP853 now reuse the existing event subdivision at cell crossings, including stages, midpoint and endpoint, with the existing refinement floor/limits. Field interpolation values, particle Boris stepping, support ownership and the strict overlap guard are unchanged. `interpolation_splits` records the added work.
- Native OPALX checks on **2026-11-27**, outside `unit_tests`, used the **72 MeV PSI Ring** fixture, one bunch and zero current. Original COF settings (`DT=4e-11 s`, position FD `1e-5 m`) now pass COF → MATCH on **one and two MPI ranks**, with byte-identical COF/MATCH JSON. The radial eigenvalue modulus error falls from **1.3763207e-3** to **4.3848747e-9**; scaled symplectic/periodic residuals are **6.201154e-9 / 8.562437e-9**. Existing limits remain **1e-8 / 1e-7 / 1e-7**. Independent half-DT and twice-FD checks also pass. These native checks preceded the latest TPS review merge; the source fix is unchanged, and the fresh integrated unit suite above includes both changes.
- Native `MULTIVARIATEGAUSS, MOMENTS=MATCHED` generated **4,096 particles** and completed one directed turn, preserving every ID and **1e-12 C** total charge. Prescribed launch widths were `SIGMAZ=1e-3 m`, `SIGMAPZ=1e-5 p/(mc)`. This remains **transverse 4D zero-current matching**; final common-time moving-frame output is not directly the fixed-section covariance, and longitudinal/radial–longitudinal/6D equilibrium is not established.
- Resolving cell crossings adds host work: COF+MATCH took approximately **20–23 s** in those local native checks. No performance optimization is claimed.
- **The separate sector-seam ownership ambiguity remains an analytic-SC guard blocker. Overlapping elements remain deferred.** This fix does not implement the periodic covariance solver, `MATCHRADIAL`, new MATCH space-charge attributes or analytic particle space charge. The issue stays open.

'''
anchor = '## Validation\n\n'
assert body.count(anchor) == 1
body = body.replace(anchor, anchor + section, 1)
for required in ['exactly one fresh bunch', 'Overlapping elements remain deferred', 'self-consistent periodic iteration', '## Remaining acceptance hardening', '## Dependencies']:
    assert required in body, required
(OUT / 'issue-update.md').write_text(body)
print('Prepared issue update:', len(body), 'characters; original restrictions retained.')
