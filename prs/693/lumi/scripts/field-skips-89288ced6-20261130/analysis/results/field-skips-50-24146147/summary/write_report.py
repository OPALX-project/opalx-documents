#!/usr/bin/env python3
"""Write a reproducible summary from collected, validated native evidence."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parent
jobs=json.loads((ROOT/'jobs.json').read_text())
r=ROOT/'evidence/analysis/results'/('field-skips-50-%s'%jobs['run_job'])
a=json.loads((r/'skip-validation.json').read_text());assert a['status']=='PASS'
s=json.loads((ROOT/'comparison-summary.json').read_text())
build=json.loads((ROOT/'evidence/build-validation.json').read_text());assert build['status']=='PASS'
t=pd.read_csv(r/'timing-comparison.csv').set_index('timer')
p=pd.read_csv(r/'matched-particle-comparison.csv')
b=pd.read_csv(r/'beam-comparison.csv')
st=pd.read_csv(r/'statistics-comparison.csv')
def table(headers,rows):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(map(str,row))+' |\n'for row in rows)
timer_names=['mainTimer','External field eval','2D5 Solve']
timer_rows=[(n,f'{t.loc[n].baseline_s_per_turn:.3f}',f'{t.loc[n].skips_s_per_turn:.3f}',f'{t.loc[n].time_change_percent:+.2f}%')for n in timer_names]
beam_rows=[]
for group,metric,label in [('turn1_longitudinal','sigma_s_m','Turn-1 sigma_s [m]'),('turn1_longitudinal','sigma_E_MeV','Turn-1 sigma_E [MeV]'),('rf_gap_0','fitted_voltage_kV','RF gap 0 fit [kV]'),('rf_gap_1','fitted_voltage_kV','RF gap 1 fit [kV]')]:
 row=b[(b.group==group)&(b.metric==metric)]
 if len(row):
  q=row.iloc[0];beam_rows.append((label,f'{q.baseline:.12g}',f'{q.skips:.12g}',f'{q.delta:+.3e}'))
particle_rows=[(q.coordinate,f'{q.std_relative_change:+.3e}',f'{q.rms_delta_over_reference_std:.3e}')for q in p.itertuples()]
text=f'''# Zero-field and monitor skips: completed LUMI comparison

Both skips are implemented and verified. Build/test job {jobs['build_job']} and unprofiled benchmark {jobs['run_job']} completed successfully. The clean baseline is job 24140990. Runtime is **{s['skips_s_per_turn']:.1f} s/turn**, versus **{s['baseline_s_per_turn']:.1f} s/turn**: **{s['speedup']:.3f}× speedup**, **{s['time_reduction_percent']:.2f}% less time**.

## Changes and contracts

`ScalingFFAMagnet::apply(pc)` returns early at exactly B0=0, avoiding scratch allocation and fringe/field arithmetic. Geometry, aperture traversal and zero-element frame transformations remain active; seeded fields are preserved. Raw field getters retain their overwrite contract. The tracker caches MONITOR presence after preparing each beamline and skips ordinary and accepted-boundary monitor traversals only when there are no MONITORs. Real MONITORs and independent passive PROBEs retain their behavior.

No physics formulas, units, public APIs or numerical tolerances changed. Six source/document/test files were overlaid on the frozen instrumentation source; unrelated current checkout changes were excluded. Before/after snapshots and source provenance are retained here. Source fingerprint: `{a['source_fingerprint']}`. HIP executable SHA256: `{a['binary_sha256']}`.

## Identical benchmark inputs

50 π mm mrad, 131,072 macroparticles; one MPI rank and one GPU; 22,854 steps at 20 ps, {s['nominal_turns']:.12f} nominal turns; full-ring mesh 128×128×763 (about 128 longitudinal cells across the 12 m bunch); 2D5 batch 128; two 60 kV RF gaps; 0.6 MeV rms initial energy spread; MAX_Y_POWER=5. Seven allocated CPUs, 64 GiB, OMP/BLAS threads=1. All 22 frozen input hashes and the executed `benchmark.in`/`case.json` match the clean baseline. Profiling environment flag is unset, the enabling log marker is absent, and no `Ext ` timers are registered.

## Native timing

{table(['Timer [s/nominal turn]','Clean baseline','Both skips','Time change'],timer_rows)}

Values use native `timing.dat` rank-maximum wall time divided by the same nominal turns. MainTimer includes startup/warmup. Legacy external timing can change asynchronous attribution when allocation/free synchronization is removed; it is not an additive partition. This is one short run per executable, without a repeated-run confidence interval. The prior profiled job 24145110 is not the speed baseline.

## Beam diagnostics

Both runs retain all 131,072 particles. Existing RF, phase, retention and longitudinal engineering gates pass unchanged. Every final ID matches the same FROMFILE row because both runs use one rank; final snapshot times and all statistics sample times agree exactly.

{table(['Diagnostic','Clean baseline','Both skips','Difference'],beam_rows)}

Final native Cartesian particle coordinates and normalized momenta are compared after sorting by ID. Removing unused frame round trips can alter floating-point rounding. No new acceptance tolerance is inferred from the differences below.

{table(['Coordinate','Relative spread change','RMS particle difference / baseline spread'],particle_rows)}

The largest emittance difference over the sampled history, normalized by that emittance's baseline maximum, is {st[st.metric.str.startswith('emit_')].max_abs_delta_over_baseline_max.max():.3e}.

All {len(st)} statistics columns contain {int(st.samples.iloc[0])} finite samples per run. Full per-column maxima/RMS differences, matched-particle differences and RF/longitudinal comparisons are in the evidence CSVs. This 1.25-turn run checks these diagnostics; it does not establish long-term tune convergence.

## Tests and reproduction

35 local OpenMP MPI test launches and 35 LUMI HIP launches passed, covering 1, 2 and 4 ranks, profiling off/on, zero-field accumulation/overwrite/aperture behavior, field evaluation, monitor/probe behavior and FFT2D5 MPI. Six local native tracker checks (MONITOR absent/present × 1/2/4 ranks) retained all particles, recorded 21 passive-probe crossings each, and 21 real-monitor records when present. These checks use a separate small engineering deck, not the benchmark. Initially rejected engineering decks used an RF-invalid enlarged step and zero charge with active FFT2D5; corrected decks preserve the original 20 ps step and use tiny positive charge. No guards or tolerances were weakened.

```bash
cd /Users/adelmann/git/opalx
/Users/adelmann/.venv-h6/bin/python output/prab-field-skips-20261130/plot_comparison.py
/Users/adelmann/.venv-h6/bin/python output/prab-field-skips-20261130/write_report.py
```

`run_local_tests.py` and `run_tracker_checks.py` reproduce local checks against `build_openmp`. `lumi/build.sbatch`, `lumi/run.sbatch`, frozen source, source manifests and immutable input manifests preserve the remote workflow. `validate_run.py` reproduces comparisons on LUMI under CrayPython with the existing analysis dependencies. `evidence/analysis/results/field-skips-50-{jobs['run_job']}/skip-validation.json` contains full results and caveats. Producer hashes in `evidence-SHA256SUMS` are verified after retrieval. Raw particle/statistics files remain on LUMI with SHA256 references in `raw-evidence-index.json`.

Remote campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-{jobs['run_job']}`. No production, 70/90 cases, commits or pushes were performed.
'''
(ROOT/'README.md').write_text(text)
print(text)
