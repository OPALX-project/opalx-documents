# One GPU after warmup: post-frame-optimisation breakdown

Existing LUMI profile job 24170448, 50 pi mm mrad, 131072 particles, one GPU/rank, release -O3 / gfx90a. No new simulation, code change, rebuild, or MPI benchmark was performed for this report.

Source: `../prab-frame-transform-20261130/evidence/analysis/steady-kernels-candidate.csv`. Exclude the first 100 tracking steps from the 512-step capture, using the existing matched window definition (first included candidate-scan start to last candidate-scan end). Window duration 7.265401894 s; summed GPU kernel duration 3.961531958 s; 85052 dispatches. The window contains 411 complete candidate-to-candidate intervals and the final candidate scan. Both builds use this same definition.

These percentages partition summed recorded GPU kernel durations. They are not clean wall-time fractions, hardware utilisation, occupancy or percent of peak performance. The profiler adds substantial overhead. There is no separately measured clean wall-time partition after warmup; the earlier 5.7% mainTimer reduction includes startup.

| Work | GPU duration (s) | GPU kernel share |
|---|---:|---:|
| 2D5 including identified FFT backend and electric-grid clear | 1.557091 | 39.31% |
| Particle-probe diagnostics | 0.526535 | 13.29% |
| Enge fringe derivatives | 0.480334 | 12.12% |
| Field candidate scan / flags | 0.479555 | 12.11% |
| Other magnet / RF kernels | 0.300254 | 7.58% |
| Aperture marking | 0.228170 | 5.76% |
| GPU copy / memset kernels with mixed caller ownership | 0.163139 | 4.12% |
| Particle moments | 0.098029 | 2.47% |
| Frame transforms, all callers | 0.071185 | 1.80% |
| Other kernels including tiny scalar fills | 0.057240 | 1.44% |

Particle-to-path projection is **9.03%**, already included in the 2D5 row. Its mean duration is 0.871 ms/dispatch. Candidate scanning is 1.157 ms/dispatch, once per step. Enge is 0.119 ms/dispatch but runs about ten times per step. Solver work is the largest attributable group. The previously reported 28.84% counted only explicitly named 2D5 kernels, omitting FFT backend launches and grid zeroing hidden under generic labels; attribution changes the breakdown, not the measured runtime.

## Generic labels resolved from existing traces

`Kokkos::Initialization Complete` is an inherited name on work occurring after warmup. GPU dispatch correlation IDs joined to HIP API records identify all 16355 occurrences, whose total duration exactly equals 0.421599376 s (10.64%):

| Launching operation | Dispatches | GPU kernel share | Ownership |
|---|---:|---:|---|
| hipModuleLaunchKernel | 3288 | 6.52% | FFT backend, attributed by sequence and source |
| hipMemcpy / hipMemcpyAsync | 2055 | 2.30% | Mixed; left unassigned |
| hipMemsetAsync | 11012 | 1.81% | Mixed; left unassigned |

The 12 module-launch kernel IDs consistently precede the known batch transpose/convolution/field kernels. Their complete predecessor/successor histograms match the four HeFFTe executor calls in `FFT2D5Poisson::transformBatch`: x forward, y forward, y backward, x backward. This is attribution from launch context plus source, not recovery of the backend's original symbol names. The 1644 synchronous copy-kernel launches also occur inside this FFT sequence, but the conservative chart leaves all copy/memset ownership open rather than distributing every mixed generic label.

`Kokkos::ViewFill-1D` fills existing arrays with a scalar; it is not an allocation timer. Its 1233 launches split as follows:

- Kernel ID 194, **411 launches / 0.156267659 s / 3.94%**: each is between `Solve2d5::solvePoissons::occupancy` and `FFT2D5Batch::green`. This matches `FFT2D5Poisson::solveBatched` clearing its electric grid with `Kokkos::deep_copy(electric.getView(), Vector3_t(0.))`. Include it in 2D5.
- Kernel ID 24, **822 launches / 0.001610741 s / 0.04%**: pairs of single-scalar updates before candidate selection. The source in `ParallelTracker::emitFromEmissionSources` refreshes mass and charge with `setM(getMassPerParticle())` and `setQ(getChargePerParticle())`; setters use `Kokkos::deep_copy` for single-value storage. Include these in other tracking work. Their tiny device duration does not measure the associated host readback/synchronisation cost.

These attributions raise identified solver work to **at least 39.31%**; some remaining copy/memset work also belongs to the solver. Do not blindly remove the electric-grid clear: empty or previously occupied slices must not expose stale fields. Reuse of allocated storage alone does not remove the need to initialise its contents.

`inspect_labels_remote.py`, `classify_labels_remote.py`, `inspect_fills_remote.py`, `kernel_context_remote.py`, their logs, and the extracted JSON retain the read-only investigation. `make_report.py` validates that every split exactly preserves original duration/count totals and checks the neighbour patterns before regrouping. No simulation was rerun.

## Recommended next optimisation

Prioritise the general **external-field candidate scan**. The current `ParallelTracker::forEachElementInBunchFrame` kernel loops over all elements for each local particle. Every support hit performs an atomic write to that element's active flag. This is the largest measured individual physics-kernel dispatch, and it repeats every step.

Test a team/tile OR reduction of the same exact support predicates, with one active-flag update per team/element instead of per particle hit. Reuse the active-flag allocation and host mirror, clearing the active range every call and handling empty ranks/lattice changes. Keep the candidate set, exact support formulas, host element order, and arbitrary placements unchanged. Do not assume all of the scan time is atomic contention: support transforms and logarithms also cost time. Compare the actual net timing; team reductions can add synchronisation and repeated loads.

Then target the solver's particle-path projection. It uses a 64-entry size_t traversal stack and reports 528 private bytes/thread; inspect depth bounds, traversal and memory traffic before choosing a general storage reduction. Preserve exact closest-segment selection and fallback for arbitrary path sizes. Private allocation alone does not prove spilling. Further Enge changes are lower priority after the recurrence/workspace work. Probe diagnostics remain a significant separate cost; reducing their work while preserving the requested records can be considered independently.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
~/.venv-h6/bin/python output/prab-post-frame-breakdown-20261201/make_report.py
```

This validates duration conservation and a 100% sum, emits annotated/grouped CSVs and source SHA provenance, and produces `one-gpu-breakdown.png/.pdf`. The raw-trace inspection scripts run read-only on LUMI via SSH; paths are explicit in the scripts. Figures were visually checked. No numerical tests are required for this reporting-only change.
