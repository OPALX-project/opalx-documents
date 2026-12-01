# CDash follow-up after complex fix — 2026-11-26

Checked pushed commit `2a2fb95e7952bff34feb8d43c2fad286ca033185`.
The dashboard testing day remains 2026-11-25. Source working tree is clean.
No source edits were made for this follow-up; the explicit request to leave the
iterator unchanged remains in force.

## Latest completed results

- OpenMP Release, one/four ranks: builds4638949/4638948, 173 tests pass each;
  50 recorded warning entries, zero errors. Captured TPS entries are the existing
  GCC13 SliceIterator overflow warning and associated equality note.
- OpenMP Debug, build4638957: 173 tests pass, 14 warning entries. After normalizing
  CI root paths and source line numbers, warning signatures match pre-fix build
  4638542 exactly. They are existing test-code dangling-else and signedness warnings.
- MI300 Release, one/four ranks: builds4638970/4638966, 173 tests pass each;
  50 warning entries, zero errors. Raw warning paths confirm build-2a2fb95e-release.
  Normalized warning signatures match previous build4638545. TPS-associated entries
  are Kokkos Getrf unused A0 plus two instantiation notes, one reaching
  LinearSolve.hpp:33 after documentation/ADL edits shifted its line number.
- New CUDA/GH200 results have not yet been posted. The latest GH200 builds shown
  are4638587/4638586/4638592, whose saved diagnostic paths confirm build-9c134924.
  Those 42 complex warnings predate the fix and cannot establish that it failed.

GitHub commit-status query for the exact pushed SHA reports OpenMP success,
GH200 pending, MI300 pending (Release results available but complete pipeline
still pending). Do not claim the patched CUDA compile or full HIP pipeline passed.

## Warning-count caveats and remaining work

CTest's default cap is50 and compiler notes can be recorded as warning entries.
Matching capped totals do not prove an identical full compiler warning set.
The OpenMP Release snapshot newly captures a LossDataSink dangling-else signature
within the cap; this warning is also present in unchanged Debug tests before the
fix, so it is not introduced by the complex-kernel patch.

Remain within current scope: leave iterator unchanged; wait for the existing
CUDA/HIP CI to validate the supported complex scalar/diagnostic error guard.
Possible subsequent cleanup is upstream Kokkos Getrf A0 and existing test warnings,
with the IPPL CMP0155 configure warning tracked separately. No suppression or
launcher change is justified by the current evidence.

Evidence: dashboard-snapshot.json and raw GraphQL warning records for three new
representative builds in this directory. Prior raw records are in its parent.

Links:
- https://my.cdash.org/builds/4638949/build
- https://my.cdash.org/builds/4638957/build
- https://my.cdash.org/builds/4638970/build
- https://my.cdash.org/builds/4638587/build (older pre-fix CUDA result)


## Completed GH200 validation — 2026-11-26 follow-up

The GH200 results are now complete and verified against build-2a2fb95e paths.
All three configurations pass173/173 tests with zero build errors:

| Configuration | Build | Previous warning records | Current warning records |
|---|---|---:|---:|
| Release, one rank | [4638984](https://my.cdash.org/builds/4638984/build) | 46 | 4 |
| Release, four ranks | [4638983](https://my.cdash.org/builds/4638983/build) | 46 | 4 |
| Debug, one rank | [4639007](https://my.cdash.org/builds/4639007/build) | 44 | 2 |

**All42 complex host/device diagnostics are gone in both Release and Debug.**
The test source's NVCC diagnostic-error guard compiled successfully.

The two Debug compiler warnings are pre-existing SpaceCharge diagnostics:
unused expectPotential helper and a signed/unsigned comparison. Release additionally
records the unchanged iterator optimization warning and its compiler note.
Each configuration still has the existing IPPL CMP0155 OLD configure warning.

GitHub status for the exact pushed SHA2a2fb95e now reports success for all three
CSCS pipelines: OpenMP, MI300 and GH200. Latest MI300 Debug and Release results
also pass173 tests each. This supersedes the pending-CI statements above.
Raw current-commit GH200 warning and configure records and the final dashboard
snapshot are saved alongside this report. No source changes were made.
