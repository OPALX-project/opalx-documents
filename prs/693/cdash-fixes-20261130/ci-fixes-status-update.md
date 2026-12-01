### KV portability, warnings and Debug regression costs

Pushed [3d5503e58d](https://github.com/OPALX-project/OPALX/commit/3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb) to `694-add-named-match-command-part1` (PR #699; follow-up to #694).

- **CUDA:** move the two KV device reductions out of private GoogleTest `TestBody` methods into namespace helpers. Device arithmetic, sampling and MPI checks remain active.
- **HIP:** explicitly value-construct optional KV diagnostics at both sites, preserving their aggregate API/default values.
- **Warnings:** use a named FILE closer and add braces around the tensor-test assertion; close-error checks and atomic output replacement are preserved.
- **Debug costs:** reuse immutable DBA reference passes/NS plans with owned lifetimes and teardown before Kokkos/MPI finalization. Mutation/skew/axis tests retain independent cells. Split native command ownership and failure checks using the existing test helper and exact GTest filters. The quarter-scale six-cell fixture scales lengths, fields, emittances and coordinate perturbations consistently, preserving the original KV tune references. A short positive COF search bound retains the late tracking-error broadcast/invalidation check.

| Local configuration | CTest targets passed | Two-rank targets | Full-suite wall time |
|---|---:|---:|---:|
| Release/OpenMP, Clang 21.1.8 | **199/199** | **20** | 22.85 s |
| Debug/OpenMP, Clang 21.1.8 | **199/199** | **20** | 312.86 s |

Four additional targets partition the existing native command checks; every command GTest case runs exactly once per rank count. Seven pre-existing conditional GTest cases skipped in each configuration; no CTest target or new regression skipped. The full-suite wall time is not the per-target timeout.

The isolated Debug DBA target improves **95.95 → 62.67 s (34.68%)**; all **19 printed numerical result lines are identical** before/after plan reuse. Shuffled one/two-rank DBA runs also pass. The isolated ownership command target takes **161.96 s**, below the unchanged 300 s per-target limit.

Both local builds, focused TPS/optics Doxygen, formatting and diff checks are clean. The committed files match the tested SHA-256 snapshot. **Numerical tolerances, timeouts, nominal DT and MPI launch patterns are unchanged.**

**CUDA/HIP compilation and execution confirmation is pending CI.** The upstream IPPL CMP0155 deprecation remains separate dependency housekeeping; no fetched dependency source or warning suppression was changed. Slurm allocation contention is a separate CI resource issue. **Overlapping elements remain deferred.**
