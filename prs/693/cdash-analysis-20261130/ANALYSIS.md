# CDash diagnosis — KV MATCH, 2026-11-30

Analysis only. `/Users/adelmann/git/opalx-match` remains clean at
`27a4f6d1a862d4d6ba4c33644d54262aeed897b6`, branch
`694-add-named-match-command-part1`, PR #699. No source, launch policy, timeout,
dependency or tolerance changes were made. No issue/PR message was posted.

## Current-build status and provenance

CDash's current dashboard day is 2026-11-29 in EST; the last refreshed snapshot
was Sunday 22:34:31 EST, i.e. the Swiss morning of November 30. Explicitly asking
CDash for November 30 returned its future-date error. Build commands/directories
identify `build-27a4f6d1-{release,debug}`; these are the correct latest MATCH sources.
`updateStep` is not supplied, so the build name alone was not used as revision proof.
GitHub reports all three current CSCS platform statuses failed.

| Build | Configuration | Result |
|---|---|---|
| 4659003 / 4659004 | OpenMP Release, jobs labelled 4/1 ranks | 195/195 pass in each job; five warning records |
| 4659037 | OpenMP Debug | 190 pass, five 300-second timeouts |
| 4659024 / 4659025 | CUDA GH200 Release/Debug | Four compile records each, two distinct source locations; tests not run |
| 4659001 / 4659000 | HIP MI300 Release/Debug | Two compile errors each; tests not run |

The earlier 69763c5b Debug jobs also timed out in both DBA test targets on OpenMP
(4658710) and MI300 (4658733). Earlier green GPU results are not validation of the
new KV sampler/command integration commit.

## 1. CUDA: device lambdas inside a private GoogleTest method

[Release diagnostics](https://my.cdash.org/builds/4659024/build),
[Debug diagnostics](https://my.cdash.org/builds/4659025/build).

`unit_tests/Distribution/TestKv.cpp:113` and `:142` put `KOKKOS_LAMBDA`
reductions directly in `TEST_F(...ShellUniformSpatialDensityAndSectionMoments)`.
GoogleTest generates a private `TestBody()`. NVCC rejects that enclosing access
for extended host/device lambdas. Both serial and MPI test binaries compile the
same file, accounting for four records. This stops the new test target, not a
reported numerical mismatch in the sampler or force implementation.

This restriction is explicitly documented in the
[CUDA 13.1.1 C++ guide](https://docs.nvidia.com/cuda/archive/13.1.1/cuda-programming-guide/05-appendices/cpp-language-support.html#extended-lambda-restrictions).
Smallest safe approach: put these reductions in namespace-scope helper functions,
as the existing `TestMultiVariateGaussian.cpp` does. Keep device execution, sample
counts, MPI reductions and numerical assertions unchanged; do not replace them
with weaker host-only checks or new compiler flags.

## 2. HIP: optional diagnostics constructibility

[Release diagnostics](https://my.cdash.org/builds/4659001/build),
[Debug diagnostics](https://my.cdash.org/builds/4659000/build).

`src/Track/MatchCmd.cpp:252` and `:329` call `candidate.kv.emplace()`.
ROCm's Clang frontend with libstdc++ 13.4 rejects the zero-argument overload because
`is_constructible_v<MatchCmd::KvDiagnostics>` evaluates false. The diagnostics type
is public, nested, and has default member initializers; it contains scalar values
and a `std::array` matrix, with no intended nonconstructible resource.

The pattern and diagnostic match the upstream report
[LLVM #59865](https://github.com/llvm/llvm-project/issues/59865). The supported
inference is a compiler/library interaction involving nested default-initialized
types, not a runtime optional-access or missing matrix allocation problem.

The smallest candidate change is explicit value construction at both sites,
`candidate.kv.emplace(KvDiagnostics{})`, preserving all defaults. A user-provided
default constructor or a complete diagnostics type outside the enclosing class
is an alternative. Verify the chosen form with a compile regression and HIP CI.

The standalone reproduction retained here passes with local Clang 21/libc++ and
container GCC 13.5/libstdc++; the exact AMD frontend is not installed locally.
A mixed GCC-preprocessed/Clang experiment fails on incompatible compiler builtins
and is **not** counted as reproducing this bug or validating a workaround. The
actual HIP failure is established directly by the CI diagnostics.

## 3. Debug: excessive accumulated test work

[Current OpenMP Debug tests](https://my.cdash.org/builds/4659037/tests).

Four targets hit the unchanged 300-second limit:

| Target | Runtime [s] | Last active test |
|---|---:|---|
| TestDbaKvSpaceCharge | 300.12 | UncoupledKvMatcherRejectsAResolvedSkewQuadrupole |
| TestDbaKvSpaceChargeMPI | 300.13 | UncoupledKvMatcherRejectsAResolvedSkewQuadrupole |
| TestMatchCmd | 300.22 | CoastingKvUsesRetainedCofSnapshotAndPublishesOnlyConvergedValues |
| TestMatchCmdMPI | 300.20 | Same command fixture |

There are no failed GTest assertion markers in the captured output. In the earlier
OpenMP Debug run, the original half-map/NS case took 93.4 s and the outer-iteration
NS case another 85.1 s, followed by several 13–35 s cases. The accumulated executable
runtime reaches 300 s near its last case. This is not evidence that the unfinished
case would pass; the timeout prevents that conclusion.

Source inspection shows repeated native source-pass/actual-half-map construction.
The command fixture performs COF and several full-ring MATCH executions, including
retained-ownership and failure checks, in a single GTest case. Cost is the leading
explanation: serial and MPI both time out, Release passes, and completed DBA
iterations satisfy the existing residual checks. An exact hotspot profile is not
available from this log.

Recommended approach: retain every numerical/ownership/failure check, remove
redundant immutable setup where lifetime permits, and partition independent
DBA/command checks into bounded test cases/targets using existing
`add_opalx_test(... ARGS --gtest_filter=...)` registration conventions. The command
fixture itself must be divided or made cheaper; merely moving the same single
long case into a separate executable would not solve its timeout. Keep the normal
MPI launcher and 300-second timeout; do not loosen numerical tolerances.

## 4. Slurm: a test that never launched

`TestTPSIntegrationMPI` (test 617963352) also timed out at 300.09 s in 4659037,
but its entire captured output is repeated Slurm step-creation retries because
the requested nodes were busy. There is no test-program output. Classify this
as CI resource/launch contention, separately from the four workload timeouts.
Do not alter TPS numerics based on this result. Inspect normal job-step scheduling
or rerun after the allocation clears, retaining the existing launch pattern.

## Warnings

- OpenMP's five records: four instantiations of `ResultJson.h:131` using
  `decltype(&std::fclose)` as a unique_ptr deleter type (`-Wignored-attributes`),
  plus one `TestAnalytic3DFieldTensor.cpp:71` unbraced `if` around a GoogleTest
  macro (`-Wdangling-else`). A named close functor and explicit braces are narrow
  cleanup candidates preserving file ownership/atomic replacement and checks.
- Failed CUDA builds capture two fclose records plus the generic failed-build
  warning; earlier successful CUDA builds captured four fclose records.
- HIP's five warning records are four overload-candidate notes from the optional
  errors plus the generic failed-build warning, not five unused-variable bugs.
- CUDA configure succeeds with the IPPL `CMP0155` OLD-policy deprecation warning.
  Treat this as separate dependency housekeeping, not the current compilation cause.

## Other branch on the same dashboard

PR #300, commit `8e98d11e`, has four CUDA test failures per job. Representative
build4655825 shows a segfault in `FailedHdf5OpenIsCheckedWithoutAssertions`, a
corresponding MPI timeout, and unknown exceptions in beam-beam field-service
tests. These are different branch/source failures, not the KV MATCH regression.
Raw outputs are retained; their deeper cause was not investigated in this task.

## Next steps

Fix the two portability blockers first, then bound the Debug fixture work and
clean the two local warning patterns. Revalidate the full local suite including
MPI and obtain fresh GPU/Debug CI results. Handle the Slurm retry and PR #300
failures separately. Overlapping elements remain deferred.

Raw snapshots, GraphQL queries/schema, compiler diagnostics, failed-test logs,
small compiler experiments and normalized `summary.json` are saved beside this
report. Local sources remain unchanged; no test rerun is claimed for this analysis.
