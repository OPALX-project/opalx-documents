# Aperture, grid-reset and FFT-plan optimization

Implemented three general changes: aperture predicates transform positions in registers and leave particle attributes unchanged; the batched Poisson solver owns one electric-grid reset; a four-entry row-plan cache pins the full batch and uses LRU for arbitrary remainder sizes. Box interception, bend/multipole arc predicates, candidate order, misalignments, field support, FFT sizes and normalization are preserved.

LUMI build/test **24153506**, full profile **24153507**, and extra-profiling-disabled run **24153508** completed. Reference runs: full profile **24150282**, disabled **24150636**. Each pair has matched profiling flags, unchanged 22 input hashes and the same 50 pi mm mrad RF case: 131,072 particles, 22,854 steps / 1.250048152108 nominal turns, 20 ps step, 128 x 128 x 763 full-ring mesh, batch capacity 128, two 60 kV gaps, 0.6 MeV rms initial energy spread, MAX_Y_POWER=5. Release -O3 -DNDEBUG HIP gfx90a.

| Runtime mode | Previous s/nominal turn | Optimized s/nominal turn | Measured ratio |
|---|---:|---:|---:|
| Extra profiling disabled | 416.54 | 320.23 | 1.301x |
| Full completed-work profile | 464.14 | 348.79 | 1.331x |

MainTimer includes startup/warmup; reported turns are nominal tracked time/reference period. Existing native 2D5 phase timers keep their pre-existing fences in both disabled runs. These are individual short runs on different nodes, so ratios do not quantify run-to-run uncertainty. Full profiling changes synchronization; use the matched disabled runs for end-to-end performance.

![Before and after](optimization-comparison.png)

| Matched full-profile scope (parents overlap children) | Previous s/turn | Optimized s/turn |
|---|---:|---:|
| Trk apertures | 99.836 | 27.919 |
| Apt frames | 70.285 | 0.000 |
| Apt mark | 24.567 | 24.615 |
| Apt query | 1.952 | 1.888 |
| 2D5 Poisson | 86.397 | 56.798 |
| Psn reset | 11.184 | 0.000 |
| Psn batch reset | 11.184 | 7.196 |
| Plan tail | 11.008 | 0.009 |
| Trk external | 164.554 | 157.514 |
| Trk probes | 45.910 | 40.702 |

Apt frames and the redundant outer Psn reset are zero in this batched case. Aperture marking now includes local-coordinate computation. The retained batch clear still handles empty occupancy and optional potential; one-rank serial fallback retains its original outer clear. Do not add inclusive parents and child scopes. The Ext frame setup child now stops after forward composition; inverse construction in the ordinary field path remains in the external parent, so that one child is not a strict before/after scope comparison.

| Batch count | Executions, including warmup | Plan misses |
|---|---:|---:|
| 1 | 14205 | 1 |
| 2 | 8649 | 1 |
| 128 | 22855 | 1 |

The cache is bounded independently of the observed 1/2 tail sizes: four native x/y plan pairs, pinned full capacity, LRU eviction for arbitrary remainders, and one shared high-water scratch. Shape/capacity changes release entries/workspace; eviction drains queued users. No lattice-specific tail sizes or padding are encoded.

![New measured distribution](tracker-opt-profile.png)

| Largest beam difference against matching reference | Profile | Disabled |
|---|---:|---:|
| Particles retained | 131072 | 131072 |
| Relative final coordinate/momentum width change | 8.59355e-10 | 8.5767e-10 |
| RMS matched-particle difference / baseline width | 3.72931e-09 | 3.45064e-09 |
| Emittance history change / baseline maximum | 8.45374e-10 | 8.44063e-10 |

Both RF-gap and longitudinal engineering checks pass. Particle IDs, timestamps and finite statistics histories are checked. Removing nonidentity floating-point transform/inverse round trips can change accumulated rounding, so full tracking output need not be bitwise identical. Existing numerical and engineering tolerances were retained. This short profile does not establish long-term tune convergence.

**Verification:** 79 local and 79 HIP MPI launches, 1/2/4 ranks with profiling off/on; full 2D5 numerics suite on one rank, cache and distributed field tests on all ranks; six local real tracker checks with monitors absent/present. New aperture tests cover generic/box/bend/curved-multipole dispatch, transformed masks, disabled/null/empty/repeated inputs, existing marks and exact preservation of R/P/E/B/spin. New cache tests exercise eviction, full-plan pinning, arbitrary counts, shape/capacity invalidation, fresh/cached fields/potential, empty slices and unchanged source density.

**Known baseline failure:** only TestCyclotronProbe.ClippedCrossingsAdvanceHistoryWithoutConsumingPassages is filtered, as in the reference gate. It expects a crossing with zero interpolated forward momentum; test and scalar headers are unchanged from baseline. The other 13 probe tests and real probe-output checks pass. Original proof is retained under known-baseline-failure; initial local fixture/compile corrections are recorded in HANDOFF, with no production tolerance adjustment.

**API:** the old one-argument aperture method remains for already-local particles. Specialized custom aperture classes must also implement the frame-aware overload used by ParallelTracker. All repository overrides were migrated. See unit_tests/Algorithms/ApertureAndFFTCacheOptimization.md. No OPAL input syntax changed. No commit or push.

Remote root: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/tracker-opt-89288ced6-20261130`. Source fingerprint `5230a6bb062f47363fc9d02cd191a6e0e00a010ee13c37f06b3d1f06eca1c328`; executable SHA256 `127a5171566a519dffd6addbdcd6999e911d981b2a5f7e05967a299234568569`. All code overlays match the tested source; producer hashes and immutable input checks are verified. Raw HDF5/stat data remains on LUMI; local evidence contains native timings, reports, logs, overlays and raw-file hash references.

Reproduce from the OPALX repository root:

```bash
/Users/adelmann/.venv-h6/bin/python output/prab-tracker-opt-20261130/analyse.py
/Users/adelmann/.venv-h6/bin/python output/prab-tracker-opt-20261130/write_report.py
```

Remaining full-profile costs: external fields 157.51 s/turn (45.2% of main), space charge including preparation 102.80 (29.5%), native probes 40.70 (11.7%), and apertures 27.92 (8.0%). External fringe derivatives are 61.21, external-field frame round trips 43.04, candidate selection 23.18, probe kernels 31.68 and first path projection 17.14 s/turn. These are nested measurements; do not sum them into a new total. The largest remaining opportunities are general external-field/frame fusion and sharing probe endpoint conversion/reductions, preserving every diagnostic record. No further optimization was implemented here.

Some unchanged stages also differ between runs: the retained grid clear, FFTs and probe kernels. Coupled cache/queue effects and node variation were not separated, so the entire reduction of those unchanged stages cannot be assigned to one code change.
