# Zero-field and monitor skips: completed LUMI comparison

Both skips are implemented and verified. Build/test job 24146146 and unprofiled benchmark 24146147 completed successfully. The clean baseline is job 24140990. Runtime is **761.2 s/turn**, versus **1061.6 s/turn**: **1.395× speedup**, **28.30% less time**.

## Changes and contracts

`ScalingFFAMagnet::apply(pc)` returns early at exactly B0=0, avoiding scratch allocation and fringe/field arithmetic. Geometry, aperture traversal and zero-element frame transformations remain active; seeded fields are preserved. Raw field getters retain their overwrite contract. The tracker caches MONITOR presence after preparing each beamline and skips ordinary and accepted-boundary monitor traversals only when there are no MONITORs. Real MONITORs and independent passive PROBEs retain their behavior.

No physics formulas, units, public APIs or numerical tolerances changed. Six source/document/test files were overlaid on the frozen instrumentation source; unrelated current checkout changes were excluded. Before/after snapshots and source provenance are retained here. Source fingerprint: `3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764`. HIP executable SHA256: `cab5ab1b2bba9ed6cf3cf51527e419290e2b5c6eff0d35ccb5fdb2e405b10d8e`.

## Identical benchmark inputs

50 π mm mrad, 131,072 macroparticles; one MPI rank and one GPU; 22,854 steps at 20 ps, 1.250048152108 nominal turns; full-ring mesh 128×128×763 (about 128 longitudinal cells across the 12 m bunch); 2D5 batch 128; two 60 kV RF gaps; 0.6 MeV rms initial energy spread; MAX_Y_POWER=5. Seven allocated CPUs, 64 GiB, OMP/BLAS threads=1. All 22 frozen input hashes and the executed `benchmark.in`/`case.json` match the clean baseline. Profiling environment flag is unset, the enabling log marker is absent, and no `Ext ` timers are registered.

## Native timing

| Timer [s/nominal turn] | Clean baseline | Both skips | Time change |
| --- | --- | --- | --- |
| mainTimer | 1061.559 | 761.171 | -28.30% |
| External field eval | 805.569 | 502.941 | -37.57% |
| 2D5 Solve | 113.196 | 113.916 | +0.64% |


Values use native `timing.dat` rank-maximum wall time divided by the same nominal turns. MainTimer includes startup/warmup. Legacy external timing can change asynchronous attribution when allocation/free synchronization is removed; it is not an additive partition. This is one short run per executable, without a repeated-run confidence interval. The prior profiled job 24145110 is not the speed baseline.

## Beam diagnostics

Both runs retain all 131,072 particles. Existing RF, phase, retention and longitudinal engineering gates pass unchanged. Every final ID matches the same FROMFILE row because both runs use one rank; final snapshot times and all statistics sample times agree exactly.

| Diagnostic | Clean baseline | Both skips | Difference |
| --- | --- | --- | --- |
| Turn-1 sigma_s [m] | 1.49908346174 | 1.49908346164 | -9.887e-11 |
| Turn-1 sigma_E [MeV] | 0.600079163088 | 0.600079163169 | +8.083e-11 |
| RF gap 0 fit [kV] | 59.3333891889 | 59.3333904551 | +1.266e-06 |
| RF gap 1 fit [kV] | 60.2286338413 | 60.2286336552 | -1.862e-07 |


Final native Cartesian particle coordinates and normalized momenta are compared after sorting by ID. Removing unused frame round trips can alter floating-point rounding. No new acceptance tolerance is inferred from the differences below.

| Coordinate | Relative spread change | RMS particle difference / baseline spread |
| --- | --- | --- |
| x | -8.535e-10 | 1.525e-09 |
| y | -3.167e-11 | 1.470e-09 |
| z | -9.533e-11 | 1.389e-09 |
| px | -3.507e-10 | 2.403e-09 |
| py | -6.939e-11 | 3.581e-09 |
| pz | -5.345e-10 | 3.196e-09 |


The largest emittance difference over the sampled history, normalized by that emittance's baseline maximum, is 8.394e-10.

All 49 statistics columns contain 22854 finite samples per run. Full per-column maxima/RMS differences, matched-particle differences and RF/longitudinal comparisons are in the evidence CSVs. This 1.25-turn run checks these diagnostics; it does not establish long-term tune convergence.

## Tests and reproduction

35 local OpenMP MPI test launches and 35 LUMI HIP launches passed, covering 1, 2 and 4 ranks, profiling off/on, zero-field accumulation/overwrite/aperture behavior, field evaluation, monitor/probe behavior and FFT2D5 MPI. Six local native tracker checks (MONITOR absent/present × 1/2/4 ranks) retained all particles, recorded 21 passive-probe crossings each, and 21 real-monitor records when present. These checks use a separate small engineering deck, not the benchmark. Initially rejected engineering decks used an RF-invalid enlarged step and zero charge with active FFT2D5; corrected decks preserve the original 20 ps step and use tiny positive charge. No guards or tolerances were weakened.

```bash
cd /Users/adelmann/git/opalx
/Users/adelmann/.venv-h6/bin/python output/prab-field-skips-20261130/plot_comparison.py
/Users/adelmann/.venv-h6/bin/python output/prab-field-skips-20261130/write_report.py
```

`run_local_tests.py` and `run_tracker_checks.py` reproduce local checks against `build_openmp`. `lumi/build.sbatch`, `lumi/run.sbatch`, frozen source, source manifests and immutable input manifests preserve the remote workflow. `validate_run.py` reproduces comparisons on LUMI under CrayPython with the existing analysis dependencies. `evidence/analysis/results/field-skips-50-24146147/skip-validation.json` contains full results and caveats. Producer hashes in `evidence-SHA256SUMS` are verified after retrieval. Raw particle/statistics files remain on LUMI with SHA256 references in `raw-evidence-index.json`.

Remote campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-24146147`. No production, 70/90 cases, commits or pushes were performed.
