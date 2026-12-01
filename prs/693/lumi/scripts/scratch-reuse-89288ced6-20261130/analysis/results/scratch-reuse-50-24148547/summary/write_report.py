#!/usr/bin/env python3
"""Summarize validated scratch reuse without mixing profiled and clean timings."""
from pathlib import Path
import json
import pandas as pd
R=Path(__file__).resolve().parent;jobs=json.loads((R/'jobs.json').read_text());s=json.loads((R/'comparison-summary.json').read_text());job=jobs['profile_job']
E=R/'evidence/analysis/results'/('scratch-reuse-50-%s'%job);a=json.loads((E/'profile-validation.json').read_text());assert a['status']=='PASS'
build=json.loads((R/'evidence/build-validation.json').read_text());assert build['status']=='PASS'and len(build['tests'])==59
cost=pd.read_csv(R/'cost-comparison.csv');t=pd.read_csv(E/'timing-comparison.csv').set_index('timer');beam=pd.read_csv(E/'beam-comparison.csv')
def table(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(map(str,row))+' |\n'for row in rows)
rows=[(n,f'{t.loc[n].baseline_profile_s_per_turn:.3f}',f'{t.loc[n].profile_s_per_turn:.3f}',f'{t.loc[n].time_change_percent:+.2f}%')for n in ['mainTimer','External field eval','2D5 Solve']]
cr=[(q.component,f'{q.baseline_s_per_turn:.3f}',f'{q.reuse_s_per_turn:.3f}',f'{q.time_change_percent:+.2f}%')for q in cost.itertuples()]
br=[]
for group,metric,label in [('turn1_longitudinal','sigma_s_m','Turn-1 sigma_s [m]'),('turn1_longitudinal','sigma_E_MeV','Turn-1 sigma_E [MeV]'),('rf_gap_0','fitted_voltage_kV','RF gap 0 fit [kV]'),('rf_gap_1','fitted_voltage_kV','RF gap 1 fit [kV]')]:
 q=beam[(beam.group==group)&(beam.metric==metric)].iloc[0];br.append((label,f'{q.baseline:.12g}',f'{q.reuse:.12g}',f'{q.delta:+.3e}'))
text=f'''# General scratch-buffer reuse: completed implementation and LUMI comparison

Per-container scratch reuse is implemented. All **59 local MPI test launches and 59 HIP launches passed** on 1, 2 and 4 ranks. One-GPU 50 π mm mrad profile **{job}** passed validation against the Enge recurrence baseline **24147655**, with unchanged inputs. Native profile runtime changed from **{s['baseline_profile_main_s_per_turn']:.1f} to {s['reuse_profile_main_s_per_turn']:.1f} s/turn**, **{s['profile_time_reduction_percent']:.2f}% less time** ({s['profile_main_speedup']:.3f}× profile speedup).

## Implementation and ownership

`ExternalFieldScratch` is owned by each ParticleContainer. Successive magnet evaluations share its four retained allocations: cylindrical positions, cylindrical fields, azimuths and a flat derivative buffer. Other containers/species have independent storage. This reuses the evaluator's four scratch arrays; allocation internal to an arbitrary fringe model remains that model's responsibility. Capacity grows geometrically when necessary; no lattice parameters, fixed particle count, field-map identity or coefficient assumptions enter the policy. Scratch contains no persistent particle state and needs no remapping during sorting, deletion or migration.

Pointer-wrapped Kokkos views expose the exact active count and derivative columns with the existing native view type/layout. Counts and orders may change within retained capacity without allocation. Unused capacity does not enter evaluation. A growth operation fences prior users before replacing storage; release fences before freeing it. ParticleContainer destruction explicitly releases scratch while particle attributes are alive. Allocation/cleanup definitions reside out of line in libopalx. Raw batch lookups keep their API and use temporary storage.

Positions, azimuths and cylindrical fields are fully overwritten before reading. Every active derivative entry is reset to zero with the default Kokkos execution instance, preserving the previous allocation-initialization semantics, including generic fringe fallbacks. Default-queue ordering permits steady-state calls without new fences. Calls for the same container must be serialized on that queue, as field accumulation already requires; borrowed views cannot escape their owner or survive growth/release. Different containers own independent storage.

No field formulas, support tests, order selection, fringe algorithm or other numerical implementation changed. The Enge recurrence remains the tested parent implementation. No numerical tolerance was relaxed. The task changed nine source/build/test/document files; snapshots and task-only diff are preserved, and unrelated dirty working-tree files were excluded from the frozen LUMI source.

## Native profile comparison

{table(['Native timer [s/nominal turn]','Enge baseline 24147655',f'Scratch reuse {job}','Time change'],rows)}

{table(['Disjoint external components [s/turn]','Enge baseline','Scratch reuse','Time change'],cr)}

The scratch setup/release row is `Ext FFA alloc` plus `Ext FFA release`. Setup now includes capacity checks, growth when required, and active derivative zeroing. The release scope clears borrowed call views; cached arrays are freed once at container cleanup, outside per-element timing. Raw lookups still free their temporary workspace in the release scope. These are deliberate lifetime changes, so the row is not a measurement of allocator calls alone. Inclusive parent timers overlap their children and are not added to the component table. The full native table is retained in evidence. Zero-field arithmetic and monitor-pass timers remain zero.

Fringe time also fell from 86.1 to 61.1 s/turn although its algorithm is unchanged. This single comparison does not separate cache/locality, queue timing and node variation contributions to that additional change; no hardware trace was collected.

Both comparisons use completed-device profiling with Kokkos fences. Single-run/node variation and timing attribution remain; these are not unprofiled performance ratios. MainTimer follows the native runtime accounting over the same 1.25-turn window and includes startup. No separate unprofiled run was submitted in this task.

## Beam diagnostics

All 131072 particles survive; both RF-gap, phase, retention and longitudinal engineering gates pass unchanged. The runs use one rank and the same FROMFILE rows, so sorted raw IDs match the same physical particles. Final snapshot times and all statistics times agree exactly.

{table(['Diagnostic','Enge baseline','Scratch reuse','Difference'],br)}

Maximum final relative coordinate/momentum spread difference is **{s['maximum_relative_final_spread_difference']:.3e}**; maximum matched-particle RMS delta divided by baseline spread is **{s['maximum_rms_particle_delta_over_reference_std']:.3e}**. All {s['statistics_columns']} statistics columns have {s['statistics_samples_per_column']} finite samples. Maximum emittance-history delta divided by its baseline maximum is **{s['maximum_emittance_history_difference_over_reference_max']:.3e}**. Full metrics are in the CSV/JSON evidence. No new acceptance tolerance is inferred; this short case does not establish long-term tune convergence.

## Tests and validation

The ScalingFFA suite now has 29 tests, including three new reuse regressions. They verify exact active view extents/layout across counts/orders, no allocation while warm, capacity growth/shrink/release, queued-reader completion before growth/free, invalid dimensions, independent containers and successive element calls. Fresh and cached fields agree bit-for-bit for Tanh, arbitrary-polynomial Enge, asymmetric Enge and the generic fallback, across empty/changing local counts, orders 0/1/2/5/12, overwrite and accumulation. A storage test also exercises 21 derivative columns independently of model limits.

The 59-launch matrix covers ParticleContainer and multi-container PartBunch, Enge/asymmetric Enge (arbitrary coefficients and all requested prefixes 0–12), complete FFA fields, timing, monitors/probes/apertures, device fields and FFT2D5. The suites run on 1/2/4 MPI ranks with profiling off/on; the generic device-field suite runs on one rank, FFT2D5 with profiling on. HIP launches use one distinct GPU per rank. Per-rank gtest completion counts are checked. Builds, source/immutable-input/dependency checks and formatting/diff checks passed.

The first GPU gate (24148252) was canceled because the initial generic-fallback test double recursively re-entered its batched wrapper through Tanh scalar evaluation; dependent profile 24148253 never ran. The fixture was replaced with a direct analytic scalar polynomial, local checks were repeated, and the full GPU matrix reran. Production scratch code and tolerances were unchanged. The intermediate fixture rebuild also caught a missing pure-virtual forwarding override, which was added before testing. Canceled-attempt logs, original snapshots and job accounting are preserved under failed-attempts/fixture-recursion.

Kokkos remains responsible for device execution. The host evaluator prepares storage and launches default-queue coordinate, azimuth, fringe and field kernels. The Enge helpers carry KOKKOS_INLINE_FUNCTION. Reuse changes storage lifetime, not the mathematical device kernel or its execution backend.

## Frozen run and evidence

50 π mm mrad; 131,072 macroparticles; 22,854 steps at 20 ps; {s['nominal_turns']:.12f} nominal turns. Full-ring 128×128×763 mesh (about 128 longitudinal cells across the 12 m bunch), 2D5 batch 128, two 60 kV RF gaps, 0.6 MeV rms initial spread, MAX_Y_POWER=5. One MPI rank/one GPU, 7 CPUs/task, 64 GiB, OMP/BLAS threads=1. All 22 input hashes and executed deck/metadata bytes match the baseline.

HIP build/test: {jobs['build_job']}. Profile: {job}. Source fingerprint: `{s['source_fingerprint']}`. Executable SHA256: `{s['binary_sha256']}`.

Remote campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/scratch-reuse-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-{job}`.
Results: `analysis/results/scratch-reuse-50-{job}/`.
Baseline: sibling `enge-recurrence-89288ced6-20261130`, profile 24147655.

Evidence includes native timing.dat, all HIP test logs, source/build/input manifests, configuration/modules, Slurm accounting, RF/longitudinal figures, matched-particle/statistics metrics and raw file SHA references. Producer hashes and the transfer archive are verified in collection-receipt.json. Large HDF5/stat outputs remain on LUMI. No commits or pushes were made.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
cmake --build build_openmp --target opalx_exe TestMultiContainerPartBunch TestParticleContainer TestEnge TestAsymmetricEnge TestExternalFieldTiming TestScalingFFAMagnet TestDeviceExternalField TestMonitor TestPassiveRingProbe TestMarkOutsideAperture TestFFT2D5Parallel --parallel 8
/Users/adelmann/.venv-h6/bin/python output/prab-scratch-reuse-20261130/run_local_tests.py
/Users/adelmann/.venv-h6/bin/python output/prab-scratch-reuse-20261130/analyse.py
/Users/adelmann/.venv-h6/bin/python output/prab-scratch-reuse-20261130/write_report.py
```

The lumi/ snapshot preserves the run/build scripts, exact source archive, manifests, dependency checks and validation. validate_profile.py reproduces the comparison under the existing CrayPython 3.11.7 environment. Completed evidence must not be overwritten by a new experiment.
'''
(R/'README.md').write_text(text);print(text)
