# Per-element frame-transform optimisation

The existing field and fringe formulas are retained. For each supported element, transform its input position inside its coordinate kernel and rotate only its newly computed field contribution inside its final kernel. Elements remain individual objects in the existing order; no cross-element kernel fusion occurs. Generic virtual fallback remains for unsupported models and subclasses. See the source documentation at `unit_tests/Algorithms/ExternalFieldProfiling.md` for physics and execution contracts.

## Paired one-GPU result

Identical baseline/candidate 512-step inputs, 131072 particles, dt=20 ps, batch size 128; same GPU, ABBA clean timing order. Compilation job 24170126, successful test job 24170447, profile job 24170448. Source fingerprint `c8ece08468415fc785d0ecf032c4f85c403d31d01dbd4c16414d980e5ebabca1`. Baseline binary `c3643db2c4abd39ea53753968a81ee2859e99005efbfd68e25ed450e2823fb2c`; candidate `03df3c129e5091e0e7499ab2f70af7e6736bd35db1132671bb43db44ccc6d5b8`.

| Measurement | Current baseline | Framed | Change |
|---|---:|---:|---:|
| Clean process time, median | 15.9442 s | 15.0445 s | -5.64% |
| Native mainTimer, median | 15.3900 s | 14.5150 s | -5.69% |

Two clean trials per executable characterize this short sample, not production uncertainty. Startup is included; native inclusive timers overlap. GPU-group comparisons use matched traces after 100 warmup steps; profiler overhead prevents interpreting their duration shares as wall-time percentages or percent of peak performance. `Kokkos::Initialization Complete` remains an unresolved generic label, not proof of startup after warmup. No full-turn runtime or tune validation is claimed.

External-field native time changes from 2.8235 to 1.8895 s (-33.08%). This inclusive native timer is subject to asynchronous attribution; use the trace to corroborate the mechanism. Named 2D5 GPU duration is essentially unchanged. Whole-array frame kernels decrease from 0.833176 to 0.071185 s (-91.46%). Post-warmup dispatch count falls from 165948 to 85052; total GPU kernel duration changes -16.36%.

Counter samples show coordinate-kernel VGPR count 96 -> 76, field-kernel VGPR count 92 -> 92, and zero reported private storage for both. Enge remains at 64 VGPR / 448 private bytes per thread. Samples are selected dispatches 5–10 and can precede tracking warmup; they do not establish steady-state occupancy or register spilling. The additional frame arithmetic modestly increases coordinate/field kernel duration while removing many whole-array kernels; evaluate the net clean timing result.

## Beam checks

All phases retain all 131072 particle IDs and finite final six-dimensional coordinates at the expected time. Candidate maximum paired-particle RMS difference divided by baseline coordinate rms: **2.905e-10**. Maximum relative change of coordinate rms: **4.668e-12**. Predeclared short-capture guards are 1e-6 and 1e-7 respectively; these are separate from unchanged C++ test tolerances. The detailed six coordinates and statistics are in `evidence/analysis/matched-particles.csv` and `statistics-comparison.csv`.

23 local and 23 HIP test launches passed, including 1/2/4 ranks. New frame regression cases cover composed 3D transforms, both radius signs, Tanh/Enge/AsymmetricEnge, orders 0–12, exact native support, zero fields, RF midpoint models, repeated accumulation, empty ranks and subclass fallback. Existing Boris, probe and 2D5 tests also pass. This short capture is insufficient to establish long-term tune/energy conservation.

The initial test launcher used the local build/bin layout and failed to find LUMI's build/unit_tests executables. Compilation had succeeded. Corrected executable discovery, reused the compiled binaries and reran all tests before profiling; no C++ source or tolerance changed for this recovery. Original workflow files are retained in the evidence with .original suffix.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
~/.venv-h6/bin/python output/prab-frame-transform-20261130/run_local_tests.py
~/.venv-h6/bin/python output/prab-frame-transform-20261130/make_report.py
```

`prepare_remote.py` verifies the immutable baseline and dependency/source/input hashes, stages only the task overlay, and submits build/tests plus a dependent short profile. It reuses an existing submission when `jobs.json` exists remotely. `watch_and_reduce.py` waits for this experiment, reduces on LUMI, and collects a SHA-verified compact archive. Large raw data remain at `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130`. The evidence includes the exact build/profile commands and native `timing.dat` references; there is no timing wrapper in the particle executable.
