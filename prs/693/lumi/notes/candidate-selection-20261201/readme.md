# Rejected team-per-element selection experiment

Correctness and beam checks pass, but this is not the retained implementation. Native mainTimer changed only -0.34%, scan kernel time +0.41%, and private storage/traffic rose substantially. The buffer-only follow-up also showed no substantial gain; both candidate changes are reverted from active source. See ../prab-candidate-buffer-reuse-20261201.

Exact element support tests are retained. One team reduces hits for one element/particle tile with integer OR, updating its active flag at most once per team. Retained device flags and host mirror are cleared on every call; no candidate membership survives across calls. The subsequent element order, field kernels, fringe formulas and frame-aware accumulation are unchanged. See unit_tests/Algorithms/ExternalFieldProfiling.md for the execution contract.

## Paired one-GPU result

Identical baseline/candidate 512-step inputs, 131072 particles, dt=20 ps, batch size 128; same GPU, ABBA clean timing order. Compilation job 24170873, successful test job 24170873, profile job 24170874. Source fingerprint `b8f0c1b322ea027da8c69ef967c81d686eaaae8043363f50af6925659be6d2b3`. Baseline binary `03df3c129e5091e0e7499ab2f70af7e6736bd35db1132671bb43db44ccc6d5b8`; candidate `2f5fb7c6e13523698f3e5abd49f95406eec215611e61466957d4250935f379dd`.

| Measurement | Current baseline | Team OR | Change |
|---|---:|---:|---:|
| Clean process time, median | 15.3694 s | 15.2694 s | -0.65% |
| Native mainTimer, median | 14.7800 s | 14.7300 s | -0.34% |

Two clean trials per executable characterize this short sample, not production uncertainty. Startup is included; native inclusive timers overlap. GPU-group comparisons use matched traces after 100 warmup steps; profiler overhead prevents interpreting their duration shares as wall-time percentages or percent of peak performance. This paired figure groups unchanged raw labels: `Kokkos::Initialization Complete` mixes FFT and memory operations, as traced in ../prab-post-frame-breakdown-20261201/README.md; it does not denote startup. No full-turn runtime or tune validation is claimed.

External-field native time changes from 1.8760 to 1.8755 s (-0.03%). This inclusive native timer is subject to asynchronous attribution; use the trace to corroborate the mechanism. Unchanged phases are compared in gpu-group-comparison.csv. Whole-array frame kernels change from 0.078062 to 0.078174 s (+0.14%). Post-warmup dispatch count changes from 85052 to 85052; total GPU kernel duration changes -1.03%.

The target candidate scan / flag GPU kernels change from 0.471967 to 0.473894 s (+0.41%) in the matched post-warmup windows. The scan label remains Boris::spatialCandidates; kernel symbols change from the tracker lambda to CandidateTeams, so both are explicitly included in the counter capture.

Candidate scan counter resources, selected dispatch duration and traffic are retained in evidence/analysis/kernel-comparison.csv. Counter samples 5–10 can precede tracking warmup, and replay changes execution; use clean timings for speed and the matched trace for after-warmup kernel costs. No claim about percent of peak performance or register spilling follows from these counters.

## Beam checks

All phases retain all 131072 particle IDs and finite final six-dimensional coordinates at the expected time. Candidate maximum paired-particle RMS difference divided by baseline coordinate rms: **1.521e-10**. Maximum relative change of coordinate rms: **2.442e-13**. Predeclared short-capture guards are 1e-6 and 1e-7 respectively; these are separate from unchanged C++ test tolerances. The detailed six coordinates and statistics are in `evidence/analysis/matched-particles.csv` and `statistics-comparison.csv`.

23 local and 23 HIP test launches passed, including 1/2/4 ranks. The new candidate test compares exact flags against the original per-hit atomic device oracle for mixed element descriptors, general transforms, support boundaries, empty ranks, full/partial tiles, changed coordinates, retained allocations and changing lattice sizes. Existing frame, fringe, RF, Boris, probe and 2D5 tests remain in the validation set. This short capture is insufficient to establish long-term tune/energy conservation.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
~/.venv-h6/bin/python output/prab-candidate-selection-20261201/run_local_tests.py
~/.venv-h6/bin/python output/prab-candidate-selection-20261201/make_report.py
```

`prepare_remote.py` verifies the immutable baseline and dependency/source/input hashes, stages only the task overlay, and submits build/tests plus a dependent short profile. It reuses an existing submission when `jobs.json` exists remotely. `watch_and_reduce.py` waits for this experiment, reduces on LUMI, and collects a SHA-verified compact archive. Large raw data remain at `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/candidate-selection-20261201`. The evidence includes the exact build/profile commands and native `timing.dat` references; there is no timing wrapper in the particle executable.
