# MATCH Debug test cost reduction

Working tree: `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`, base `5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0`. Four unit-test/CMake files changed. No production code, public APIs, dependencies or input files changed. Published commit `53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e`; committed files match the tested source hashes.

## Changes

- Replace the 30-element, six-cell command fixture with a closed ring of three combined-function sector bends, radius 0.5 m and field index 0.2. Keep actual COF solving and repeated KV matching, historical lattice/species ownership, failed-rerun invalidation, exact rank agreement, and output alias/permission checks. The independent uniform-channel KV equilibrium supplies the phase reference with the same 2e-4 tolerance. Current, emittances and DT remain unchanged; NS=8 controls the smaller ring's splitting accuracy. Positive command assertions now retain OpalException diagnostics.
- Scale the DBA numerical fixture by the exact power of two a=1/16: geometry and emittances multiply by a; dipole fields by 1/a; gradients by 1/a^2; transverse/longitudinal positions and position FD perturbations by a. Slopes, momentum, current, gamma and nominal DT remain fixed. Scale the independent Hill/envelope reference and its integration step consistently. Dimensionless KV physics, expected tunes, field/profile/current comparisons and acceptance thresholds are preserved.
- Divide the independent DBA studies into standard filtered CTest targets. Separate the finite-length scan; split the outer NS sweep into 2/4/8/16 and 16/32, repeating 16 to preserve the 16->32 refinement ratio. All NS1/2/4/8/16/32/64, finite-length/profile/sign, current, action, seed/damping, truncation, reversed-mode, failure, overlap and skew checks remain.
- Reserve two CTest CPU slots per rank for these host/OpenMP studies, preventing oversubscription under -j8. The existing helper constructs every launch. No MPI executable/flags/rank counts or timeout properties changed.

## Coverage and numerical acceptance

All 19 original GTest cases remain. Splitting adds two named cases (12 DBA and 9 command cases total), with every case selected exactly once per one/two-rank configuration. All 164 original assertion macros remain, with one additional source-presence assertion. The audit confirms every original NEAR tolerance and LT/LE/GT/GE bound is unchanged. The old aggregate numerical workload is partitioned, not removed. The suite grows from 47 to 59 related CTest targets, including 24 two-rank targets. See reproducible `audit_registration.py` and JSON audits.

## Final validation

| Configuration | Passed targets | Two-rank targets | Total [s] | Slowest target [s] |
| --- | ---: | ---: | ---: | ---: |
| Debug/OpenMP | 59/59 | 24 | 116.50 | 24.66 |
| Release/OpenMP | 59/59 | 24 | 17.77 | 3.48 |

Every target is below 30 seconds. Existing conditional OrbitThreader cyclotron benchmark skip is unchanged; no CTest target or new case is skipped. Build/compiler logs are warning-free. clang-format dry-run and git diff whitespace checks pass. All four diffs were reviewed. Final source SHA-256 hashes and the patch are retained.

Original six Debug target comparisons (one rank / two ranks):

- Snapshot ownership: 201.75/201.46 -> 10.49/10.51 s.
- Failed reruns: 200.88/200.68 -> 9.84/9.84 s.
- DBA default aggregate: 87.69/90.30 -> 17.30/16.97 s, with independent studies now in additional targets, all also below 30 s.

Commands use the existing Clang21.1.8 toolchain and pinned SDK. Configurations run sequentially with OMP_NUM_THREADS=2, OMP_PROC_BIND=false, ctest -j8 and the same related-test filter, expanded to include every new DBA target. Timing includes process startup and CTest scheduling; it is not an isolated production benchmark. Full per-target data is in TIMINGS.md/timings.csv; JUnit and LastTest logs retained. CUDA/HIP timing still needs CI. Committed and pushed as `53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e` on user instruction.

Build note: these configurations must reconfigure sequentially because the existing revision generator writes a shared source-tree header. A concurrent retry hit this generator race; both final builds succeeded after sequential reconfiguration. No build-system production fix was included.

Publication verified: [issue #694](https://github.com/OPALX-project/OPALX/issues/694#issuecomment-7271013816) and [PR #699](https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7271014302); both descriptions also updated.
