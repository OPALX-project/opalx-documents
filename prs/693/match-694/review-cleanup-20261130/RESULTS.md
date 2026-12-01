# MATCH review cleanup

Implemented locally in `/Users/adelmann/git/opalx-match` on
`694-add-named-match-command-part1`, starting from `53aaf57c0`.
No changes have been committed or pushed.

| Finding | Implementation | Regression evidence |
|---|---|---|
| 1 and 5: output safety and duplicate publication policies | COF and MATCH share input-alias validation and the existing atomic writer, preserving mode/group and new-file creation permissions. Each command keeps its own JSON schema. | Main/CALL inputs, spelling/symlink/hard-link aliases, replacement and creation permissions, long basenames, failed-publication cleanup. MATCH is tested through command execution. |
| 2: omitted KV force below MINBINEMITTED | The shared solver dispatch owns a lazy emission gate. Instantaneously injected KV bypasses it; PIC behavior is unchanged. Positive current requires at least three samples and resolved positive transverse covariance. | Four particles below the default threshold receive the independently calculated nonzero force. Empty, insufficient and collinear populations fail clearly. One/two ranks, including empty ranks. |
| 3: stale live lattice | COF captures ordered native lattice configuration; TRACK and RUN compare it before allocation. Immutable results remain usable for historical analysis. Changed geometry, placement, aperture, magnetic coefficients, fringe configuration or loaded map identity require fresh COF/MATCH. | Unchanged cloning accepted; same-name field/geometry changes, nested membership/order/reflection, bend and FFA fringe parameters, named fringe-model bindings, cyclotron scaling/coils and map reloads checked. Actual TRACK rejects stale MOMENTS; fresh COF/MATCH restores compatibility. |
| 4: unintegrated production APIs | CanonicalModes6D and finite-bunch transport live in test-only support, preserving their numerical studies. Coasting KV reference slicing and chart support remain in production. | All existing numerical studies pass. The production archive contains zero prototype symbols, and installation no longer includes CanonicalModes6D.h. |
| 6: duplicate accepted eigensolve | The matcher returns diagnostics from its fresh accepted verification. MATCH reports that result, without another solve or independent phase ordering. MPI broadcasts the returned emittances. | NS convergence and reversed phase-order studies verify returned x/y diagnostics, actions, phases and numerical residuals. |
| 7: repeated sampling preparation | TRACK prepares validated projection, covariance, KV factor and reference momentum once before allocation. KV copies this value; Gaussian sampling continues to use the prepared covariance and its existing draws. | Factor reconstruction, longitudinal widths, input ownership, preallocation rejection, KV shell law and statistical convergence, Gaussian regressions, one/two ranks. |

The lattice signature compares values without a probabilistic hash. Immutable map
identity tokens are pinned independently of device grids; value snapshots do not
extend Kokkos grid lifetime. Field-map cache semantics remain unchanged: editing
a file while its cached map is alive does not reload it. A new COF field model or
new field parameters must extend the configuration encoding; unsupported models
are rejected. Overlapping elements remain deferred.

The KV preparation uses equilibrated Cholesky factorization. This can change
floating-point roundoff in individual samples; the shell law, target covariance,
random draws/seeds and sampling kernel are unchanged. Gaussian draws remain
separate from KV shell draws. No numerical tolerances, timeouts or MPI launch
patterns were changed.

| Configuration | All CTest targets, including MPI | Wall time | Same 59 MATCH-related targets | Longest MATCH target |
|---|---:|---:|---:|---:|
| Release | 211/211 passed | 78.23 s | 59/59 passed | 3.87357 s |
| Debug | 211/211 passed | 280.77 s | 59/59 passed | 25.9905 s |

Two existing tests outside the MATCH set exceed 30 seconds in Debug:
`TestFFT2D5Numerics` (70.4246 s) and `TestCartesianPIC3DAlgorithms` (36.9345 s).
They passed and were left unchanged. Both final builds were warning-free.
Modified/new C++ files were formatted; `git diff --check` passes.
An existing conditional OrbitThreader benchmark skip remains unchanged.

Native DBA validation used copies of the existing 1000 A, NS=16, 256-particle
input on one and two ranks, outside unit_tests. Only copied tracking controls
changed: MAXSTEPS=1 and explicit TURNS removed. Both runs exited successfully;
the output records GlobalTrackStep=1 and TIME=1.25e-11 s. COF and MATCH JSON
outputs are byte-identical between ranks. This checks normal setup and the first
tracking step, not one-turn equilibrium. Original ring inputs are untouched.
The first smoke attempt retained explicit TURNS, which overrides MAXSTEPS; those
two task-owned runs were stopped and their logs preserved before the bounded rerun.

Reproduction:

```sh
cmake --build build_openmp -j 8
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j8
cmake --build build -j 8
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build --output-on-failure -j8
```

Run build configurations sequentially because the revision generator writes a
shared source header. Saved JUnit/LastTest logs and `match-timings.csv` contain
individual results. `summarize_validation.py` reproduces the timing summary.
`review.patch` includes all new files; `tested-source-sha256.json` identifies the
validated sources, verified unchanged after both suites and native smoke runs.
CUDA/HIP execution has not been validated locally.
