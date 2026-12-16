# PR #705: fence-only IPPL migration fix

Published as [IPPL commit 6652e385](https://github.com/IPPL-framework/ippl/commit/6652e385dbf7c493d7875d54cd354a2d6b822275) on `codex/pr705-migration-metadata-fence`. Trackers: [IPPL #631](https://github.com/IPPL-framework/ippl/issues/631) and [OPALX #706](https://github.com/OPALX-project/OPALX/issues/706); the OPALX issue explicitly links to the IPPL issue. The validation below used the original base plus this exact header change. The earlier reference-path test commit is separate. No source PR was opened; upstream merge and OPALX dependency integration remain pending.

## Actual dependency and changed file

The existing OPALX CMake cache selects `FETCHCONTENT_SOURCE_DIR_IPPL=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/deps/ippl`. That checkout is at **`4f6530cced0d1319bd7397a148c707bbff7f778e`**, not the older revision in the user's edited Mac IPPL tree.

The single production source file changed by the published commit is:

`/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/deps/ippl/src/Particle/ParticleSpatialLayout.hpp`

Validation used base `4f6530cced0d1319bd7397a148c707bbff7f778e` plus this header diff: 6 insertions, 3 deletions. The same code is now committed as `6652e385dbf7c493d7875d54cd354a2d6b822275` on `codex/pr705-migration-metadata-fence`. Patched header SHA256: `59f4103b4f3f2098222d23edb16f0b11124094813714988cb9c7a718d3d7516f`.

Mac patch: [ippl-migration-fence.patch](ippl-migration-fence.patch). Both forward application to the clean dependency and reverse `git apply --check` on the changed tree pass. The separate original and patched headers are preserved for review.

## Completion evidence and implementation

The unpatched header has a synchronous two-argument copy of `nDest`, followed by three execution-space copies and an immediate host read of `destRanks_h_`. It has no completion fence for those later copies. Its preimage blob starts `5042a8d`, matching the relevant header preimage in #700's original migration patch.

The actual Kokkos 5.2 source used in this build confirms the asynchronous path:

- `core/src/Kokkos_CopyViews.hpp`: contiguous rank-one view copies with an explicit execution space call `DeepCopy<dst_memory_space, src_memory_space, ExecSpace>(exec_space, ...)` without a post-copy fence on that path.
- `core/src/HIP/Kokkos_HIP_DeepCopy.hpp`: the HIP execution-space specialization calls `DeepCopyAsyncHIP(instance, ...)`.
- `core/src/HIP/Kokkos_HIP_DeepCopy.cpp` and `Kokkos_HIP_Instance.hpp`: this reaches `hip_memcpy_async_wrapper` / `hipMemcpyAsync` on that instance's stream, without a completion fence there.

The fix uses one `position_execution_space metadataExec` for the destination-rank prefix, send counts and send offsets, then calls `metadataExec.fence("particle migration metadata ready")` before the first host metadata read. The existing synchronous `Kokkos::deep_copy(nDest_h_, nDest_d_)` is unchanged.

No `setCountExchangeMode` API or FFT2D5 Alltoall selection is restored. Constructor defaults, count-exchange implementation, kernels, ownership rules and numerical tolerances are unchanged. This changes host/device synchronization: it waits for the metadata copies on their own execution-space instance, rather than relying on incidental serialization or optional timer fences. Expected physical invariants are unchanged particle count, IDs, positions, momenta and fields; the synchronization prevents host consumers from using incomplete metadata.

## LUMI validation

Job **24252139**, project `project_465002453`, completed in **7 min 55 s**, exit 0, on `nid005036`: two MI250 GCDs, HIP gfx90a, 100 GB host allocation; incremental build `--parallel 20`. Other running jobs were untouched.

Entry point: the existing OPALX test `FFT2D5ParallelTest.MigrationHalosAndFieldsMatchDirectConvolution`, through `solver.solve()` → `migrateToSlabs()` → `particles.update()` → IPPL spatial-layout update. The sources begin on rank zero, with nonzero charge in the other rank's slab. The sparse case transfers the only particle to the other slab owner. The test checks deposited density and fields against direct convolution, total particle count, and positions/momenta/fields by ID over open/closed paths, CIC/containing-slice deposits and two solves. This is real migration, not merely an MPI launch or a one-rank timing case.

The cached build defines `IPPL_ENABLE_TIMER_FENCES=true` automatically; the fixture passes zero arguments to IPPL, so an external `--timer-fences off` argument would not reach it. For validation only, the fixture temporarily sets the existing `Timer::enableFences=false` and logs its value on every rank. The original fixture is restored byte-for-byte afterward; the OPALX working tree is clean. The validation-only source is preserved as `TestFFT2D5Parallel.validation.cpp`.

External profiler build options are OFF, Kokkos debug is OFF, OPALX stage-profiling environment flags are 0, and Kokkos tool / forced-HIP-serialization settings were unset for the test process. Logs confirm `Timer::enableFences=0` on each rank.

Results:

- Before the fence patch: two HIP ranks passed, with timer fences off.
- After the patch: one HIP rank passed.
- After the patch: three independent two-HIP-rank launches passed on both ranks, with timer fences off. Separate MPI launches avoid attempting to reinitialize MPI after finalization.
- Source hash checks, `git diff --check`, changed-lines IPPL formatting and temporary fixture formatting pass. The archived production executable at `bin/opalx` retains its original SHA256.

Evidence: `before-np2/run.log`, `after-np1/run.log`, `after-np2/run-1.log` through `run-3.log`, `validated.patch`, source/binary SHA files, `profiling-config.txt`, `timer-build-flags.txt`, restricted `environment.txt`, and `VALIDATED`. Remote evidence is under `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/migration-fence-20261204`; it is copied into this Mac directory.

## Repeating the GPU check

Within an allocated two-GPU job, use the existing validated test binary (its fixture is built with timer fences disabled; verify the recorded SHA before relying on that):

```sh
migration_root=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
sha256sum --check "$migration_root/migration-fence-20261204/after-test-binary.sha256"
cd "$migration_root/migration-fence-20261204/after-np2"
export OMP_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_TRACKING=0 OPALX_PROFILE_EXTERNAL_FIELDS=0
unset KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY KOKKOS_TOOLS_TUNE_INTERNALS
unset HIP_LAUNCH_BLOCKING AMD_SERIALIZE_KERNEL AMD_SERIALIZE_COPY HIP_API_BLOCKING
srun --ntasks=2 --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
  "$migration_root/build/unit_tests/SpaceCharge/TestFFT2D5Parallel" \
  --gtest_filter=FFT2D5ParallelTest.MigrationHalosAndFieldsMatchDirectConvolution
```

The saved batch script reproduces the before/after experiment from a clean dependency checkout at the stated SHA and clean OPALX checkout at `5c9f64624b302da4205a5e47bc02c6c6273cf5a1`. It deliberately refuses to overwrite a pre-existing dependency diff. Rebuilding after the original fixture has been restored removes the temporary timer override, so preserve/reapply the validation-only fixture when reproducing a fresh build.

## Limits and preserved work

The baseline also passed: **no stale-metadata failure was reproduced**. These results validate the explicit ordering change and migration invariants; they do not establish that an observed production failure was caused by this missing fence.

No CPU/OpenMP, four-rank, inter-node, long tracking or full-ring performance benchmark was run for this patch. No performance gain is claimed. Only the solver test binary was rebuilt; the archived tracking executable intentionally remains unchanged. A production native executable must be rebuilt against this dependency change before using the fix in tracking.

The fix is published on the IPPL feature branch. It has not been merged or wired into OPALX FetchContent; OPALX #706 tracks dependency integration. All existing Mac IPPL edits and unrelated artifacts remain untouched. The reference-path test commit is unchanged, and there are no remaining OPALX source edits from the temporary fixture instrumentation.
