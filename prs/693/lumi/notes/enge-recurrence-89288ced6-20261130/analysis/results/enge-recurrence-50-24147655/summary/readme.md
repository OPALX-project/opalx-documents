# General Enge recurrence: completed implementation and LUMI comparison

The general Enge recurrence is implemented, all **47 local MPI test launches and 47 HIP launches pass**, and the unchanged one-GPU 50 π mm mrad profile **24147655** passes beam validation. Fringe evaluation is **3.793× faster** in this profile comparison; total profile runtime changes from **783.9 to 539.7 s/turn** (**31.15% less time**). The reference is completed-device profile 24147062, after zero-field/monitor skips and before recurrence.

## Implementation and scope

`Enge::getEngeImpl` now evaluates a factorial-normalized Taylor prefix of arbitrary polynomial h with Horner's method, then exponential and reciprocal series recurrences. Multiply by n! to return derivatives. The sign branch uses exp(-h) when h>=0 and exp(h) otherwise, keeping the exponential constant term at most one. Both edge contributions and derivative parity are unchanged. The same shared helper serves symmetric and asymmetric Enge, host and device, all supported orders 0–12, and arbitrary coefficient arrays; there is no field-map-specific branch.

Kokkos execution is retained: Enge::functionHost launches Kokkos::parallel_for at Enge-inl.icc:39, whose device lambda calls functionDevice, functionPoint and getEngeImpl. The helpers carry KOKKOS_INLINE_FUNCTION. Each particle evaluates the recurrence within its GPU thread; particles run in parallel. Workspace arrays are thread-private and may occupy registers or device local memory. The scalar host API uses the same math on the CPU. The functionHost name describes the launcher, not CPU execution of the batched field kernel.

Existing derivative tables, setupWorkspace/hN/gN helpers and public signatures remain. getEnge uses hNVec/gNVec as scratch and returns the completed prefix in ws.enge; setupWorkspace prepares the separate legacy gN helper. Documentation and a helper regression describe this. Scratch allocation, field support, other field models, particle selection and physical field formulas are unchanged. No buffer reuse, interpolation, cutoff, lower-order expansion or other optimization entered this source snapshot. Floating-point evaluation order changes; no numerical tolerance was loosened.

Task files: src/AbsBeamline/EndFieldModel/Enge-inl.icc, Enge.h; unit_tests/AbsBeamline/EndFieldModel/TestEnge.cpp and EngeRecurrence.md. Frozen source uses the tested field-skip parent plus exactly these four files, excluding all unrelated live-checkout edits. Before/after snapshots, changed-file hashes and reviewed diff are preserved.

## Profile timing

| Native timer [s/nominal turn] | Table baseline 24147062 | Recurrence 24147655 | Time change |
| --- | --- | --- | --- |
| mainTimer | 783.890 | 539.739 | -31.15% |
| External field eval | 521.740 | 280.869 | -46.17% |
| 2D5 Solve | 114.316 | 113.756 | -0.49% |


| Disjoint external component scopes [s/turn] | Table baseline | Recurrence | Time change |
| --- | --- | --- | --- |
| Fringe derivatives | 326.467 | 86.077 | -73.63% |
| Allocation + release | 97.564 | 97.652 | +0.09% |
| Frame transforms | 45.374 | 44.894 | -1.06% |
| Other FFA arithmetic | 23.118 | 22.922 | -0.85% |
| Candidate selection | 22.943 | 23.231 | +1.26% |


The component table does not include overlapping parent timers; it is not a complete partition. Raw all-timer values remain in the evidence. Zero-field arithmetic and monitor-pass timers remain zero. No scratch-buffer implementation changed; any allocation/release timing movement is observed profiling-run variation/attribution rather than a buffer optimization.

Both runs use completed-device profiling with Kokkos fences. Ratios include profiling overhead and single-run/node variation. This is one short run per executable; it is not an unprofiled speedup measurement or a repeated-run confidence interval. The previous unprofiled current-skip run 24146147 remains a separate performance reference and is not mixed into the stage-speedup calculation.

## Beam comparison

All 131072 particles survive with unchanged RF, phase, retention and longitudinal engineering gates. Both runs use one rank and identical FROMFILE rows, so sorting by raw ID matches the same physical particles; final times and statistics sample times agree exactly.

| Diagnostic | Table baseline | Recurrence | Difference |
| --- | --- | --- | --- |
| Turn-1 sigma_s [m] | 1.49908346164 | 1.49908346164 | +1.180e-12 |
| Turn-1 sigma_E [MeV] | 0.600079163208 | 0.600079163322 | +1.141e-10 |
| RF gap 0 fit [kV] | 59.3333908408 | 59.3333901777 | -6.631e-07 |
| RF gap 1 fit [kV] | 60.2286340731 | 60.2286337749 | -2.982e-07 |


Maximum final relative coordinate/momentum spread change: **6.597e-12**. Maximum matched-particle RMS difference divided by baseline spread: **2.313e-09**. All 49 statistics columns have 22854 finite samples. Maximum emittance-history difference divided by its reference maximum: **1.953e-11**. Full coordinate, moment and per-column differences are in CSV/JSON. These are quantitative comparisons under existing engineering gates, not newly introduced numerical acceptance thresholds or long-term tune convergence claims.

## Tests

The new general-reference test covers empty/constant, linear, quadratic, negative-slope, degree 6 and degree 13 coefficient arrays; four fringe scales; zeros/near-zeros; every requested prefix 0–12; batched host/device and scalar output. It checks independent product-rule derivatives and compact-table values using the existing 128-epsilon absolute monomial-sum roundoff bound. A tail test checks finite prefixes at exponents ±40/700/1000 and relative first-derivative accuracy, plus the legacy workspace helpers. Existing expanded-table, mutation/clone/rescale/configuration, invalid-order/output-shape and workspace-guard tests remain and pass.

The 47-launch matrix on each platform covers Enge and asymmetric Enge, timer wiring, complete ScalingFFA fields, monitors/probes/apertures, device fields and FFT2D5. MPI ranks 1/2/4 run with profiling off/on (FFT2D5 with profiling on; generic device-field suite on rank 1). HIP MPI launches use one distinct GPU per rank. Per-rank gtest completion counts are checked. Local build and formatting/diff checks pass. No pre-existing tolerance changed.

## Frozen inputs and build

50 π mm mrad; 131,072 macroparticles; 22,854 steps at 20 ps; 1.250048152108 nominal turns. Full-ring 128×128×763 grid (~128 longitudinal cells across 12 m bunch), 2D5 batch 128, two 60 kV gaps, 0.6 MeV rms initial spread, MAX_Y_POWER=5. One MPI rank/one GPU, 7 CPUs/task, 64 GiB, OMP/BLAS threads=1. All 22 input hashes and executed benchmark.in/case.json match the baseline. The recurrence supports all orders 0–12 independently of this benchmark's order 5.

HIP build/test job: 24147654. Profile job: 24147655. Source fingerprint: `cc5a69f8fb3268a165d94a1c954765cb258bd076424dad8974bd6d5553e11303`. Executable SHA256: `c33aa444e10ac16d645d837496ea6095f00c76c12845feaeaa033d1e041245ac`.

Remote campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-recurrence-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-24147655`.
Results: `analysis/results/enge-recurrence-50-24147655/`.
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
