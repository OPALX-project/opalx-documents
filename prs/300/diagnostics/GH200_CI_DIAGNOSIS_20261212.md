# GH200 CI: established failures and next checks

Recorded 16 December from the retained 12 December CI evidence for the published
PR300 merge. This is a read-only diagnosis, not a source fix or a new run.
The review did not change physics, tolerances, test selection or dependencies.

## Result

| Check | Verified result |
| --- | --- |
| CUDA/sm90 Debug and Release builds | Both pass |
| Unit job variants: Debug one-rank, Release one-rank and Release four-rank allocation | Each reports 226/230 CTest entries passing |
| Combined regression artifact | 44 simulations pass; 436/436 numerical checks pass; no failed, crashed or broken regression checks |
| New generic solver-hook tests and three self-field-clear diagnostics | Pass on CUDA |

The red regression-job result comes from the four failing unit entries, not a
failed regression-deck numerical comparison. The job-allocation name does not
override explicit CTest rank counts: the failing entries launch one or two
ranks, and their four-rank-only non-slab case is skipped. Pipeline checks for
MI300 and OpenMP were green when inspected. These are dated CI observations,
not a claim that every current check or production GPU trajectory is validated.

## Two distinct symptom groups

1. `TestBeamBeamDiagnosticsWriter` segfaults with exit 139 during
   `BeamBeamDiagnosticsIOTest.FailedHdf5OpenIsCheckedWithoutAssertions`, which
   deliberately corrupts an HDF5 append target. Its two-rank counterpart
   `TestBeamBeamDiagnosticsWriterMPI2` crashes on rank zero and times out after
   30 s. The preceding normal writes and selected failure/retry tests pass.
2. `TestBeamBeamFieldServices` and its MPI2 counterpart fail three test bodies:
   `CopyDoublesEAndCancelsBAtExactOverlap`,
   `LongitudinalCutoffRetainsParticlesAndAllowsReentry`, and
   `GaussianFieldsAndPassiveWitnessGather`. The available log only reports
   "Unknown C++ exception thrown in the test body." It supplies no exception
   type, detecting method or explanatory message.

Both `OpalException` and IPPL's `IpplException` are non-`std::exception` types;
GTest's generic output therefore cannot identify which one was thrown. The
field fixtures call the prepared `SpaceChargeSolver::solve()` directly, rather
than the new population hook. This localizes the symptoms but does not establish
their cause or rule out other merged-code/dependency effects. There is no
evidence here for changing physical tolerances or disabling the tests.

The diagnostic writer already has native-HDF5 append preflight and guarded
error-stack pause/resume in the published source. Do not propose simply adding
that existing workaround again. The HDF5 crash is independent of the local
AppleClang/libc++ comparator compilation failure: these CUDA builds completed.

Primary source locations (in the sibling OPALX checkout):
[diagnostic writer](../../../../opalx-beambeam/src/Structure/H5BeamBeamDiagnosticsWriter.cpp),
[diagnostic tests](../../../../opalx-beambeam/unit_tests/Structure/TestBeamBeamDiagnosticsWriter.cpp),
[field-service tests](../../../../opalx-beambeam/unit_tests/SpaceCharge/TestBeamBeamFieldServices.cpp).

## Durable evidence and reproduction

GitLab project 82981356, pipeline 3189181651, pipeline IID 3070:

- [Release unit job and failure trace](https://gitlab.com/cscs-ci/ci-testing/webhook-ci/mirrors/6151408209445194/694321096757981/-/jobs/18908965252).
- [Debug unit job](https://gitlab.com/cscs-ci/ci-testing/webhook-ci/mirrors/6151408209445194/694321096757981/-/jobs/18908965251).
- [Four-rank allocation unit job](https://gitlab.com/cscs-ci/ci-testing/webhook-ci/mirrors/6151408209445194/694321096757981/-/jobs/18908965253).
- [Combined regression job](https://gitlab.com/cscs-ci/ci-testing/webhook-ci/mirrors/6151408209445194/694321096757981/-/jobs/18908965254).

The [compact evidence record](GH200_CI_EVIDENCE_20261212.json) preserves the
verified counts, failing entries and representative error text without copying
CI environment dumps, credentials or transient access state. Full fetched job
metadata, public UI traces and regression `run.json` remain under
`/Users/adelmann/git/opalx-beambeam/sandbox/gh200-pr300-20261212/`. The published
regression artifact path within job 18908965254 is:

`regression-results-gpu-cuda-gh200/runs/pr-300_Implement_Colliding_Beams__IP_Element__/gpu-cuda-gh200/20261212-083248-066c/run.json`.

To repeat the inspection without a CI rerun, query that pipeline's jobs with
the public GitLab API and use the job page's advertised `/trace` endpoint.
The REST `/api/v4/projects/82981356/jobs/<job>/trace` endpoint returned 401 during
the original review; public UI trace access worked. Do not treat inaccessible
artifacts or generic exception text as a successful test or an established cause.

## Next actions, only when implementation/run work is requested

Expose both legacy exception types' detecting method and message in the
field-service tests, retaining existing assertions. For the corrupt-file test,
obtain a backtrace and compile-time/runtime HDF5 versions, then distinguish a
library failure from wrapper cleanup or collective error propagation. Do not
patch upstream dependencies, relax scientific criteria, publish a speculative
fix, or restart CI without the appropriate task authorization.

The requested Lumi pull/build/1-and-2-rank smoke gate and conditional Track-12
comparison did not start: SSH was closed before login twice on 12 December with
"Maintenance break ongoing". No remote source, data or jobs were changed.
Current Lumi availability has not been rechecked as part of this note update.
Full-length source-symmetry job 24128024 is an older, separate submission whose
data remain unreviewed here; do not merge its status with the blocked new request.
