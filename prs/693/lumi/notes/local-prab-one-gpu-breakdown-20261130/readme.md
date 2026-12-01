# Current one-GPU timing breakdown

Existing post-Enge-workspace capture, LUMI job 24159204; one GPU / one MPI rank, 50 pi mm mrad, 131072 particles, release -O3 -DNDEBUG / gfx90a. No new simulations were submitted for this analysis.

The figure and grouped CSV use `../prab-enge-workspace-20261130/evidence/analysis/steady-kernels.csv`, excluding the first 100 tracking steps from the 512-step trace. Source hashes and binary identity are in `provenance.json`. Total recorded kernel duration is 5.034541 s within an 8.125441 s traced window. Summed kernel duration divided by the window is not a hardware utilisation or peak-throughput measurement; remaining time includes host activity, transfers, launch gaps, and profiler overhead.

## Results and interpretation

| Work | Share of summed GPU kernel duration |
|---|---:|
| All named 2D5 kernels | 22.73% |
| Frame transforms, all callers | 18.42% |
| Particle-probe diagnostics | 12.29% |
| Unresolved generic profiler label | 10.19% |
| Enge fringe derivatives | 9.44% |
| External-field candidate scan / flags | 9.38% |
| Other magnet / RF kernels | 5.92% |
| Aperture marking | 4.46% |
| Generic view fill, unresolved callers | 4.07% |
| Particle moments | 1.96% |
| Other kernels | 1.14% |

The 2D5 group includes FFT2D5, Solve2d5, and Solver2d5 names. Particle-to-path projection alone is 6.93% of all kernel duration; this is a child of the solver group, not an additional category. External-field candidate, Enge, and other magnet/RF kernels sum to 24.75%. Adding all frame kernels gives 43.17%, but the frame total includes other callers and must not be presented as an exact external-field subtotal.

`Kokkos::Initialization Complete` is a generic trace label occurring after warmup; its 10.19% is not evidence of startup cost. Generic fills likewise need parent-call correlation before attribution.

Clean, unprofiled paired runs give median process time 16.2285 s and native mainTimer 15.685 s over 512 steps. Selected inclusive native timers: external-field evaluation 2.911 s, 2D5 Solve 2.801 s, and one-time 2D5 Warmup 6.092 s. Native timers overlap and asynchronous GPU execution limits attribution; they are not an additive wall-time breakdown. Tracing has substantial overhead. A new full-turn runtime for this build has not been measured.

## Next optimisation

Prioritise frame-aware external-field evaluation. `ParallelTracker::forEachElementInBunchFrame` currently transforms the live particle container into an element frame, applies the element, then transforms it back. `ParticleContainer::transformBunch` changes positions and rotates momentum, accumulated E/B, and optional spin. Instead, transform each input position locally and rotate only that element's new field contribution back into the bunch frame. Keep the existing separate Enge recurrence initially to avoid expanding per-thread live storage through aggressive fusion.

This must preserve arbitrary rigid transforms and misalignments, exact field support, arbitrary supported fringe coefficients/orders, field accumulation, and spin semantics. Retain a generic fallback for unsupported element interfaces. No lattice-specific approximations or diagnostic removal are proposed. Floating-point accumulation changes require particle-level comparison and the usual 1/2/4-rank correctness tests when implemented; performance work remains on one GPU.

Next candidates are the conservative field-candidate scan and solver particle-path projection. The latter has a 64-entry size_t traversal stack in `FFT2D5Algorithm::findClosestPathSegment` and reports 528 bytes of private storage per thread; that motivates inspection, not a claim that all private storage is spilling or removable. Resolve the generic profiler labels from existing trace correlations before assigning the remaining work. No speedup is promised before measurement.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
MPLCONFIGDIR=/tmp/prab-one-gpu-mpl /Users/adelmann/.venv-h6/bin/python output/prab-one-gpu-breakdown-20261130/make_report.py
```

Outputs: `gpu-kernel-breakdown.csv`, `annotated-kernels.csv`, `current-native-timers.csv`, `provenance.json`, and `one-gpu-breakdown.png/.pdf`.
