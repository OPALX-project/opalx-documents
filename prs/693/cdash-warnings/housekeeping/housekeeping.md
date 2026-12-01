# Warning housekeeping — 2026-11-26

Implemented locally in `/Users/adelmann/git/opalx-tps`, on the existing PR #693 branch, based on `630f881766d8a50b99d801daebddeaba9c9ffc35`. Committed and pushed as `e5f18a4923c8dc1eedcec791dd504822816e9b54` to the existing PR #693 branch, following explicit user authorization. Local tree is clean; remote branch and PR head verified.

## Enge bounds and initialization

The warnings exposed a real bounds defect: derivative order 12 is supported inclusively, but the three workspace arrays held only 12 entries (orders 0–11). They now hold 13 entries. Configuration and workspace share the same maximum, and cleanup releases every table entry, including order 12.

Enge and AsymmetricEnge scalar, pointer and batch host entry points now reject orders outside 0–12 before computing `n+1`, allocating views or launching work. Batch output shapes are checked. Invalid device orders abort in the common workspace setup before any workspace access; valid requests initialize exactly the prefix subsequently read. Initialized coefficient/index tables and sufficient pointer output storage remain caller preconditions. Inline Doxygen records the supported range and error behavior.

Three added regression cases cover the highest order with independent constant-polynomial values, zero higher derivatives, scalar/pointer/batch agreement, a workspace boundary canary, inclusive table cleanup, invalid negative/13/INT_MAX orders, wrong output dimensions, and unchanged outputs after rejected requests. A compile-time assertion also checks workspace capacity. Existing numerical formulas and tolerances are unchanged.

## Test housekeeping

Added braces around nine conditional GoogleTest assertions in five test files, resolving dangling-else warnings without changing assertions or conditions.

Removed 17 obsolete conditional groups for `OPALX_FFT2D5_ALGORITHM_USE_IPPL_2D_POISSON_SOLVER` and the now-unused `PhiValue`/`expectPotential` helper. That optional production path was already removed in commit `25f74268997dc90dc4847d11513ac1341b8548cd`. The cleanup retains the branches that were already active with the undefined macro, including all native convolution and field reference checks. It changes neither the production solver nor numerical tolerances.

## Validation

- Release/OpenMP build with Clang 21.1.8 succeeded; its incremental build log contains no warnings or errors.
- Full existing CTest suite: **173/173 passed**, including `TestEnge`, `TestAsymmetricEnge`, and the two-rank `TestLossDataSinkMPI` and `TestCyclotronProbeMPI` tests. Existing launch configuration was retained. Runtime: 68.43 seconds.
- GCC 13.5.0 Linux ARM64 compile checks: all four original Enge-related translation units reproduce `-Wmaybe-uninitialized`; all four patched units compile with `-Werror=maybe-uninitialized` and no such warning. These are compile checks, not Linux runtime tests. Commands, original snapshots and results are saved alongside this report.
- Five changed test translation units pass Clang syntax checks with `-Werror=dangling-else -Werror=unused-function` using their actual build compile commands.
- Root clang-format checks pass for all 11 changed files; `git diff --check` passes. Final diff reviewed.

Full build/test logs are `full-build.log` and `full-tests.log`; compiler check results are `gcc13-results.json` and `strict-warning-results.json` in this directory.

CUDA/HIP compilation and execution of this patch remain for CI after publication. No warning suppressions or fetched dependency changes were introduced. Previously identified upstream Kokkos/IPPL warnings are outside this source cleanup.
