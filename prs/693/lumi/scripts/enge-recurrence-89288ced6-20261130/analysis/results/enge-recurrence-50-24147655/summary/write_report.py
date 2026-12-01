#!/usr/bin/env python3
from pathlib import Path
import json
import pandas as pd
R=Path(__file__).resolve().parent;j=json.loads((R/'jobs.json').read_text());s=json.loads((R/'comparison-summary.json').read_text());job=j['profile_job']
E=R/'evidence/analysis/results'/('enge-recurrence-50-%s'%job);a=json.loads((E/'profile-validation.json').read_text());assert a['status']=='PASS'
t=pd.read_csv(E/'timing-comparison.csv').set_index('timer');cost=pd.read_csv(R/'cost-comparison.csv');beam=pd.read_csv(E/'beam-comparison.csv')
build=json.loads((R/'evidence/build-validation.json').read_text());assert build['status']=='PASS'and len(build['tests'])==47

def table(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(map(str,row))+' |\n'for row in rows)
rows=[(n,f'{t.loc[n].baseline_profile_s_per_turn:.3f}',f'{t.loc[n].profile_s_per_turn:.3f}',f'{t.loc[n].time_change_percent:+.2f}%')for n in ['mainTimer','External field eval','2D5 Solve']]
costrows=[(q.component,f'{q.baseline_s_per_turn:.3f}',f'{q.recurrence_s_per_turn:.3f}',f'{q.time_change_percent:+.2f}%')for q in cost.itertuples()]
beamrows=[]
for group,metric,label in [('turn1_longitudinal','sigma_s_m','Turn-1 sigma_s [m]'),('turn1_longitudinal','sigma_E_MeV','Turn-1 sigma_E [MeV]'),('rf_gap_0','fitted_voltage_kV','RF gap 0 fit [kV]'),('rf_gap_1','fitted_voltage_kV','RF gap 1 fit [kV]')]:
 q=beam[(beam.group==group)&(beam.metric==metric)].iloc[0];beamrows.append((label,f'{q.baseline:.12g}',f'{q.recurrence:.12g}',f'{q.delta:+.3e}'))
text=f'''# General Enge recurrence: completed implementation and LUMI comparison

The general Enge recurrence is implemented, all **47 local MPI test launches and 47 HIP launches pass**, and the unchanged one-GPU 50 π mm mrad profile **{job}** passes beam validation. Fringe evaluation is **{s['fringe_speedup']:.3f}× faster** in this profile comparison; total profile runtime changes from **{s['baseline_profile_main_s_per_turn']:.1f} to {s['recurrence_profile_main_s_per_turn']:.1f} s/turn** (**{s['profile_time_reduction_percent']:.2f}% less time**). The reference is completed-device profile 24147062, after zero-field/monitor skips and before recurrence.

## Implementation and scope

`Enge::getEngeImpl` now evaluates a factorial-normalized Taylor prefix of arbitrary polynomial h with Horner's method, then exponential and reciprocal series recurrences. Multiply by n! to return derivatives. The sign branch uses exp(-h) when h>=0 and exp(h) otherwise, keeping the exponential constant term at most one. Both edge contributions and derivative parity are unchanged. The same shared helper serves symmetric and asymmetric Enge, host and device, all supported orders 0–12, and arbitrary coefficient arrays; there is no field-map-specific branch.

Kokkos execution is retained: Enge::functionHost launches Kokkos::parallel_for at Enge-inl.icc:39, whose device lambda calls functionDevice, functionPoint and getEngeImpl. The helpers carry KOKKOS_INLINE_FUNCTION. Each particle evaluates the recurrence within its GPU thread; particles run in parallel. Workspace arrays are thread-private and may occupy registers or device local memory. The scalar host API uses the same math on the CPU. The functionHost name describes the launcher, not CPU execution of the batched field kernel.

Existing derivative tables, setupWorkspace/hN/gN helpers and public signatures remain. getEnge uses hNVec/gNVec as scratch and returns the completed prefix in ws.enge; setupWorkspace prepares the separate legacy gN helper. Documentation and a helper regression describe this. Scratch allocation, field support, other field models, particle selection and physical field formulas are unchanged. No buffer reuse, interpolation, cutoff, lower-order expansion or other optimization entered this source snapshot. Floating-point evaluation order changes; no numerical tolerance was loosened.

Task files: src/AbsBeamline/EndFieldModel/Enge-inl.icc, Enge.h; unit_tests/AbsBeamline/EndFieldModel/TestEnge.cpp and EngeRecurrence.md. Frozen source uses the tested field-skip parent plus exactly these four files, excluding all unrelated live-checkout edits. Before/after snapshots, changed-file hashes and reviewed diff are preserved.

## Profile timing

{table(['Native timer [s/nominal turn]','Table baseline 24147062',f'Recurrence {job}','Time change'],rows)}

{table(['Disjoint external component scopes [s/turn]','Table baseline','Recurrence','Time change'],costrows)}

The component table does not include overlapping parent timers; it is not a complete partition. Raw all-timer values remain in the evidence. Zero-field arithmetic and monitor-pass timers remain zero. No scratch-buffer implementation changed; any allocation/release timing movement is observed profiling-run variation/attribution rather than a buffer optimization.

Both runs use completed-device profiling with Kokkos fences. Ratios include profiling overhead and single-run/node variation. This is one short run per executable; it is not an unprofiled speedup measurement or a repeated-run confidence interval. The previous unprofiled current-skip run 24146147 remains a separate performance reference and is not mixed into the stage-speedup calculation.

## Beam comparison

All 131072 particles survive with unchanged RF, phase, retention and longitudinal engineering gates. Both runs use one rank and identical FROMFILE rows, so sorting by raw ID matches the same physical particles; final times and statistics sample times agree exactly.

{table(['Diagnostic','Table baseline','Recurrence','Difference'],beamrows)}

Maximum final relative coordinate/momentum spread change: **{s['maximum_relative_final_spread_difference']:.3e}**. Maximum matched-particle RMS difference divided by baseline spread: **{s['maximum_rms_particle_delta_over_reference_std']:.3e}**. All {s['statistics_columns']} statistics columns have {s['statistics_samples_per_column']} finite samples. Maximum emittance-history difference divided by its reference maximum: **{s['maximum_emittance_history_difference_over_reference_max']:.3e}**. Full coordinate, moment and per-column differences are in CSV/JSON. These are quantitative comparisons under existing engineering gates, not newly introduced numerical acceptance thresholds or long-term tune convergence claims.

## Tests

The new general-reference test covers empty/constant, linear, quadratic, negative-slope, degree 6 and degree 13 coefficient arrays; four fringe scales; zeros/near-zeros; every requested prefix 0–12; batched host/device and scalar output. It checks independent product-rule derivatives and compact-table values using the existing 128-epsilon absolute monomial-sum roundoff bound. A tail test checks finite prefixes at exponents ±40/700/1000 and relative first-derivative accuracy, plus the legacy workspace helpers. Existing expanded-table, mutation/clone/rescale/configuration, invalid-order/output-shape and workspace-guard tests remain and pass.

The 47-launch matrix on each platform covers Enge and asymmetric Enge, timer wiring, complete ScalingFFA fields, monitors/probes/apertures, device fields and FFT2D5. MPI ranks 1/2/4 run with profiling off/on (FFT2D5 with profiling on; generic device-field suite on rank 1). HIP MPI launches use one distinct GPU per rank. Per-rank gtest completion counts are checked. Local build and formatting/diff checks pass. No pre-existing tolerance changed.

## Frozen inputs and build

50 π mm mrad; 131,072 macroparticles; 22,854 steps at 20 ps; {s['nominal_turns']:.12f} nominal turns. Full-ring 128×128×763 grid (~128 longitudinal cells across 12 m bunch), 2D5 batch 128, two 60 kV gaps, 0.6 MeV rms initial spread, MAX_Y_POWER=5. One MPI rank/one GPU, 7 CPUs/task, 64 GiB, OMP/BLAS threads=1. All 22 input hashes and executed benchmark.in/case.json match the baseline. The recurrence supports all orders 0–12 independently of this benchmark's order 5.

HIP build/test job: {j['build_job']}. Profile job: {job}. Source fingerprint: `{s['source_fingerprint']}`. Executable SHA256: `{s['binary_sha256']}`.

Remote campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-recurrence-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-{job}`.
Results: `analysis/results/enge-recurrence-50-{job}/`.
Baseline campaign: sibling `field-skips-89288ced6-20261130`, profile 24147062.

Evidence contains the source/build/input manifests, all 47 HIP test logs, modules/configuration, Slurm accounting, timing.dat, RF/longitudinal plots, particle/statistics comparisons and raw-file SHA references. Producer hashes and the retrieved archive are verified in collection-receipt.json. Large raw HDF5/stat files remain on LUMI. No commits or pushes were made.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
cmake --build build_openmp --target opalx_exe TestEnge TestAsymmetricEnge TestExternalFieldTiming TestScalingFFAMagnet TestDeviceExternalField TestMonitor TestPassiveRingProbe TestMarkOutsideAperture TestFFT2D5Parallel --parallel 8
/Users/adelmann/.venv-h6/bin/python output/prab-enge-recurrence-20261130/run_local_tests.py
/Users/adelmann/.venv-h6/bin/python output/prab-enge-recurrence-20261130/analyse.py
/Users/adelmann/.venv-h6/bin/python output/prab-enge-recurrence-20261130/write_report.py
```

The frozen lumi/ workflow preserves the exact build/run scripts, dependency checks, source archive and analysis dependencies. validate_profile.py reproduces the remote comparison under CrayPython 3.11.7. submit_remote.py records job IDs before dependency submission to avoid duplicate jobs on retry. A new experiment must use its own output/job record rather than overwrite this completed evidence.
'''
(R/'README.md').write_text(text);print(text)
