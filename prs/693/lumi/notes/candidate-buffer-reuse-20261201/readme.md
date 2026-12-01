# Candidate flag-buffer reuse experiment

Conclusion: correctness passes, but the measured native mainTimer reduction is only 0.21% in two trials per executable with overlapping trial ranges. This does not demonstrate a meaningful runtime improvement. Both candidate-selection changes were reverted from the active source at the user’s request. The earlier frame and Enge improvements are preserved; staged trial patches and data remain available. No further OPALX tracking micro-optimisation is planned before the IPPL design work.

In this tested variant, the original particle-wise scan and exact support predicates were retained, and its device flag allocation and host mirror were reused, with every active flag cleared each call. No candidate membership survives across calls. Field kernels, arithmetic, element order and frame-aware accumulation are unchanged. The preceding team-per-element experiment was correct but did not improve scan time, so it is retained as a rejected experiment in ../prab-candidate-selection-20261201.

## Paired one-GPU result

Identical baseline/candidate 512-step inputs, 131072 particles, dt=20 ps, batch size 128; same GPU, ABBA clean timing order. Compilation job 24171330, successful test job 24171330, profile job 24171331. Source fingerprint `a77fef98c57cd72750bf996d9fd2abb0a69bf5b72ac601a7c1e6373d1dafcb59`. Baseline binary `03df3c129e5091e0e7499ab2f70af7e6736bd35db1132671bb43db44ccc6d5b8`; candidate `2b01e9357a34730a15de1e8196caf198aab3e5a5956cac59ae6ff23f8e5e8c62`.

| Measurement | Current baseline | Buffer reuse | Change |
|---|---:|---:|---:|
| Clean process time, median | 15.0931 s | 15.0175 s | -0.50% |
| Native mainTimer, median | 14.5250 s | 14.4950 s | -0.21% |

Two clean trials per executable characterize this short sample, not production uncertainty. Startup is included; native inclusive timers overlap. GPU-group comparisons use matched traces after 100 warmup steps; profiler overhead prevents interpreting their duration shares as wall-time percentages or percent of peak performance. This paired figure groups unchanged raw labels: `Kokkos::Initialization Complete` mixes FFT and memory operations, as traced in ../prab-post-frame-breakdown-20261201/README.md; it does not denote startup. No full-turn runtime or tune validation is claimed.

External-field native time changes from 1.8940 to 1.8745 s (-1.03%). This inclusive native timer is subject to asynchronous attribution; use the trace to corroborate the mechanism. Unchanged phases are compared in gpu-group-comparison.csv. Whole-array frame kernels change from 0.070647 to 0.070390 s (-0.36%). Post-warmup dispatch count changes from 85052 to 85052; total GPU kernel duration changes -0.62%.

The target candidate scan / flag GPU kernels change from 0.479682 to 0.477514 s (-0.45%) in the matched post-warmup windows. The scan label remains Boris::spatialCandidates; kernel symbols change from the tracker lambda to CandidateSelection::scan, so both are explicitly included in the counter capture.

Candidate scan counter resources, selected dispatch duration and traffic are retained in evidence/analysis/kernel-comparison.csv. Counter samples 5–10 can precede tracking warmup, and replay changes execution; use clean timings for speed and the matched trace for after-warmup kernel costs. No claim about percent of peak performance or register spilling follows from these counters.

## Beam checks

All phases retain all 131072 particle IDs and finite final six-dimensional coordinates at the expected time. Candidate maximum paired-particle RMS difference divided by baseline coordinate rms: **1.559e-10**. Maximum relative change of coordinate rms: **3.531e-13**. Predeclared short-capture guards are 1e-6 and 1e-7 respectively; these are separate from unchanged C++ test tolerances. The detailed six coordinates and statistics are in `evidence/analysis/matched-particles.csv` and `statistics-comparison.csv`.

23 local and 23 HIP test launches passed, including 1/2/4 ranks. The new candidate test compares exact flags against the original per-hit atomic device oracle for mixed element descriptors, general transforms, support boundaries, empty ranks, full/partial tiles, changed coordinates, retained allocations and changing lattice sizes. Existing frame, fringe, RF, Boris, probe and 2D5 tests remain in the validation set. This short capture is insufficient to establish long-term tune/energy conservation.

## Decision context for IPPL integration

Pause broad tuning of OPALX tracking after this comparison. Candidate selection and external-field evaluation are adapter/tracker costs rather than the portable 2D5 solver core. Freeze a versioned numerical and performance baseline, keep the existing tests and NAFF/beam analysis as acceptance checks, and use a bounded hardware-characterisation pass to inform new geometry, projection, FFT batching, data-layout and halo interfaces. The identified 39.3% solver fraction is a GPU-kernel duration share, not a recoverable fraction of clean application wall time. See roofline-readiness.md and installed-counter-definitions.json for present measurement coverage and missing FP64/calibration data; no extra roofline jobs have been started.

OrbitThreader already computes reference states in memory, but currently retains the complete sample vector only for enabled transfer-map generation and moves it into the map builder. FFT2D5 still loads a file once on first initialisation, then retains the device path. The PRAB inputs explicitly supply reference-path.dat with32769points. The proposed IPPL boundary is an immutable in-memory path view/geometry, with orbit generation and optional file loading/export in the OPALX adapter. Sampling must be explicit: current path logs contain decimated step midpoints at8significantdigits, whereas transfer-map samples are endpoints; they must not be silently substituted. No path-handling implementation was changed by this experiment.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
~/.venv-h6/bin/python output/prab-candidate-buffer-reuse-20261201/make_report.py
```

The active working tree has been restored to the pre-experiment frame-optimisation files. Restored-source test logs live in restored-baseline/ and restore-tests.log (23 launches,633 per-rank cases); restoration.json records exact hashes. To rebuild the rejected experiment, use task.patch or evidence/overlay in a separate checkout over the recorded frame baseline, rather than applying it to the active source.

`prepare_remote.py` verifies the immutable baseline and dependency/source/input hashes, stages only the task overlay, and submits build/tests plus a dependent short profile. It reuses an existing submission when `jobs.json` exists remotely. `watch_and_reduce.py` waits for this experiment, reduces on LUMI, and collects a SHA-verified compact archive. Large raw data remain at `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/candidate-buffer-reuse-20261201`. The evidence includes the exact build/profile commands and native `timing.dat` references; there is no timing wrapper in the particle executable.
