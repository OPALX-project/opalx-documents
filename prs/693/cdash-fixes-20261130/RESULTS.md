# CDash portability, warning and Debug-cost fixes

Implemented and validated, **committed and pushed**, in /Users/adelmann/git/opalx-match,
branch `694-add-named-match-command-part1`, based on `27a4f6d1a862d4d6ba4c33644d54262aeed897b6`. Published in [3d5503e58d](https://github.com/OPALX-project/OPALX/commit/3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb); #694 and PR #699 have been updated.
Overlapping elements remain deferred. The final patch changes seven files.

## Changes and preserved behavior

- CUDA: move the KV shell and radial-density device reductions into namespace
  helpers, outside private GoogleTest TestBody methods. Kernel arithmetic,
  sample populations, MPI reductions and assertions remain the same.
- HIP: explicitly value-construct KvDiagnostics at both optional emplace sites,
  bypassing the nested default-constructor trait problem while preserving the
  public aggregate and all initial values.
- Warnings: replace the attributed fclose function-pointer deleter with a named
  close functor, retaining explicit close-error checks and atomic replacement.
  Add braces around the GoogleTest assertion that caused dangling-else warnings.
- DBA fixture: reuse an immutable reference pass and NS-keyed external plans.
  Their lattice/reference storage stays alive with them and is destroyed before
  Kokkos/MPI finalization. Geometry/field/axis mutation cases still get fresh cells.
- Command fixture: separate snapshot ownership from failed-rerun checks using
  existing add_opalx_test and GTest filters. Each case is selected exactly once
  per rank count; future unrelated cases remain in the ordinary target.
  A short positive MAXPATH induces a late COF tracking failure and MPI error
  broadcast, retaining invalidation coverage without a failed full-turn solve.

The native six-cell command fixture uses geometric similarity with a=1/4:
L,R -> a*(L,R), B -> B/a, gradient -> gradient/a^2, normalized RMS emittances
-> a*emittances at fixed momentum/current. Thus transverse positions scale by a,
mechanical transverse momenta stay fixed, and coasting KV tunes are invariant.
Apertures, section positions, position perturbations, coordinate scales and
search bounds scale consistently. The nominal DT remains 12.5 ps; NS=2 and
Richardson=1 remain. The original reference tune values and their 2e-4 test bound
are unchanged. No production field, covariance, matching or transport algorithm
was changed; plan reuse and geometric scaling are test-only.

**All numerical assertion/tolerance expressions were retained.** COF success
is checked by throwing fixture construction with the existing catch/failure
path. Normalized production tolerances/defaults, all existing test timeouts and
all MPI launcher prefixes are unchanged. New targets retain the standard 300 s
per-target timeout. Four additional registrations bring the suite from 195 to 199
targets, with two additional MPI targets (18 -> 20).

## Final validation

| Configuration | Passed targets | Two-rank targets | Total wall time [s] |
|---|---:|---:|---:|
| Release/OpenMP | 199/199 | 20 | 22.85 |
| Debug/OpenMP | 199/199 | 20 | 312.86 |

Clang 21.1.8, the normal local libomp/MPI configuration and the same macOS 26.2
SDK/dependency source directories as the existing Release build. Both final
full suites used the unchanged launcher and command:

```sh
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build --output-on-failure -j 8
```

No CTest targets skipped. The same seven pre-existing conditional GTest cases
skipped in each configuration; no new regression skipped. All complete logs,
JUnit records and skip inventories are retained here. Both full builds and final
rebuilds have zero compiler warnings; focused TPS/optics Doxygen has zero warnings.
Clang-format dry-run/Werror, git diff --check and inventory audits pass.

Final full-Debug target times, including suite scheduling/load:

| Target | Time [s] |
|---|---:|
| TestDbaKvSpaceCharge | 90.80 |
| TestDbaKvSpaceChargeMPI | 90.26 |
| TestMatchCmdKv_PreservesRetainedCofSnapshot | 200.91 |
| TestMatchCmdKv_PreservesRetainedCofSnapshotMPI | 200.53 |
| TestMatchCmdKv_FailedRerunsInvalidateResults | 200.81 |
| TestMatchCmdKv_FailedRerunsInvalidateResultsMPI | 199.65 |

Each remains below its unchanged 300 s limit. Full-suite total time is the time
for all 199 targets, not a per-target timeout.

## Cost and numerical checks

Isolated one-rank Debug DBA target, same launcher and OMP=2, with no task build/test
load: **95.95 -> 62.67 s**, a
**34.68% reduction** (1.53x speedup).
The 19 printed round-trip numerical result lines (NS refinement, covariance
errors, tunes, outer residuals/iterations and lower-current comparison) are
**identical before/after reuse**. All original assertions remain active.

The isolated Debug snapshot-ownership command target passes in **161.96 s**.
It still performs two actual MATCH executions around parser mutations. The final
full-suite command targets take about 200 s under concurrent load; unscaled
intermediate targets took 280-283 s. Those suite measurements have differing
scheduling/load and are not a controlled speedup benchmark.

Additional shuffled Release DBA runs on one and two ranks passed (seed 694),
checking reuse without dependence on GTest execution order. The unscaled DBA
physics/oracle/NS/seed/overlap/skew regressions remain in the suite.

## Limits and publication state

Actual CUDA/HIP frontends and GPU hardware are not available locally; the two
portability fixes await confirmation in CI for the pushed commit.
The observed IPPL CMP0155 CMake-policy deprecation is upstream dependency
housekeeping; fetched dependency code and warning suppression flags were not
changed. Slurm step-creation contention is a separate CI allocation issue.

Published commit `3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb` is pushed. [Issue update](https://github.com/OPALX-project/OPALX/issues/694#issuecomment-7269007609) and [PR update](https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7269010248) were read back and verified, including refreshed issue/PR descriptions. See
review.patch, tested-source-hashes.json, results.json, assertion-audit.json,
inventory-audit.json and numerical-equivalence.json for the final reviewed state.
