# TPS integrated into OPALX — 2026-11-24

Completed goal: import the reviewed working TPS library into src/tps, integrate
its numerical tests in unit_tests/tps, update Doxygen, build OPALX and run all unit
tests. Checkout: /Users/adelmann/git/opalx-tps, existing issue-692 branch. No commits
or pushes. The standalone /Users/adelmann/git/opal-tps baseline remains external;
no baseline, build artifacts or duplicate dependency sources were imported.

## Implementation and review

- src/tps/CMakeLists.txt defines TPS::tps (two implementation sources, C++20,
  PIC). opalx links it publicly; include <tps/tps.hpp>. Header installation uses
  OPALX's existing include/opalx tree; the TPS archive and copyright are installed.
- cmake/TPSDependencies.cmake requires OPALX/IPPL's existing Kokkos target and
  reuses an existing Kokkos Kernels target, or finds/fetches Kernels 5.2. It does
  not configure a second backend/runtime or enable IPPL eigenanalysis providers.
- All 24 imported C++ source/header files match the standalone working library
  except Array2D's copy-constructor declaration now spells the same type as
  Array2D<T> explicitly. This fixes full-tree Doxygen template matching without
  changing the API, arithmetic or ownership. No numerical tolerance changes.
- Existing regression mains/examples retained, test-bed-only baseline branches
  removed. All 22 headers compile independently. There are 29 TPS-labelled CTest
  cases: 27 imported cases plus TestTPSIntegration and TestTPSIntegrationMPI.
- New integration fixture uses the real IPPL MPI/Kokkos lifecycle, OPALX linkage,
  checked drift/kick composition/Jacobian, rank-distinct particles evaluated in a
  Kokkos kernel with independent workspace, explicit synchronization/data copying,
  analytic expected results, collective failure reduction and exception coexistence.
- OPALX_ENABLE_UNIT_TESTS adds unit_tests/tps. Existing OPALX linear-map/tune
  implementations have not yet migrated to TPS.
- OPALX_BUILD_DOCS adds opalx_docs and strict focused tps_docs targets, including
  output-directory creation. Doxyfile.in uses configured checkout/build/IPPL paths,
  reads .dox/.md, includes examples, and removes obsolete/invalid config entries
  (notably TAGFILES=YES). TPS is a page linked from OPALX's existing mainpage.
- Mathematical/workflow/review documentation imported under src/tps/docs, adapted
  for OPALX. .gitignore explicitly allows these source docs. README links to them;
  scoped .clang-format policies retained. Copyright notice preserved.
- git diff --check and clang-format --dry-run --Werror pass. Imported source diff,
  target dependency/include/install wiring, test registration and docs reviewed.

## Validation

Fresh build_openmp: Release, Homebrew LLVM21/libomp, gfortran, macOS26.2 SDK,
clean fetched IPPL-3.5.0, Kokkos/Kokkos Kernels5.2, OpenMP CPU backend.

- Full cmake --build build_openmp -j 4 succeeds: OPALX executable/library, all
  unit-test targets and independent TPS header checks.
- OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp
  --output-on-failure -j 2: **167/167 passed**, including **29 TPS cases** and
  dedicated one-/two-rank integration. Total real time58.45s.
- Local CMake MPIEXEC_PREFLAGS=--oversubscribe;--bind-to;none. Without these,
  OpenMPI could not launch any rank and reported no available slots; that was an
  environment/launcher failure before assertions. Direct two-rank TPS integration
  and the subsequent full CTest run pass with the flags.
- tps_docs and opalx_docs both succeed after final source/config changes.
  Focused warning log build_openmp/tps-doxygen-warnings.log is zero bytes.
  No TPS diagnostics or errors in the final full-reference log. Full reference
  still emits unrelated warnings in existing OPALX/IPPL documentation (not globally
  warning-free). Verified pages.html links to the generated TPS overview.
- HTML: build_openmp/docs/tps/html/index.html and
  build_openmp/docs/html/index.html. Full-reference filenames are shortened;
  TPS overview currently d1/dee/a16800.html, reached through pages.html/mainpage.
- Logs: /tmp/opalx-tps-configure.log, /tmp/opalx-tps-build.log,
  /tmp/opalx-tps-all-tests.log, /tmp/opalx-tps-docs-final.log.

## Reproduction and environment diagnosis

Reuse build_openmp with cmake -S . -B build_openmp, then the commands above.
For a fresh local cache, select:
  -DCMAKE_BUILD_TYPE=Release -DPLATFORMS=OPENMP
  -DOPALX_ENABLE_UNIT_TESTS=ON -DBUILD_TESTING=ON -DOPALX_BUILD_DOCS=ON
  -DOPALX_USE_STANDARD_FOLDERS=ON
  -DCMAKE_C_COMPILER=/opt/homebrew/opt/llvm@21/bin/clang
  -DCMAKE_CXX_COMPILER=/opt/homebrew/opt/llvm@21/bin/clang++
  -DCMAKE_Fortran_COMPILER=/opt/homebrew/bin/gfortran
  -DCMAKE_OSX_SYSROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.2.sdk
  -DCMAKE_OSX_DEPLOYMENT_TARGET=26.2
  -DOpenMP_C_FLAGS=-fopenmp=libomp -DOpenMP_CXX_FLAGS=-fopenmp=libomp
  -DOpenMP_C_LIB_NAMES=omp -DOpenMP_CXX_LIB_NAMES=omp
  -DOpenMP_C_INCLUDE_DIR=/opt/homebrew/opt/libomp/include
  -DOpenMP_CXX_INCLUDE_DIR=/opt/homebrew/opt/libomp/include
  -DOpenMP_omp_LIBRARY=/opt/homebrew/opt/libomp/lib/libomp.dylib
  '-DMPIEXEC_PREFLAGS=--oversubscribe;--bind-to;none'

Source-only FetchContent overrides reuse clean downloaded dependency trees:
KOKKOS, KOKKOSKERNELS, HEFFTE under /Users/adelmann/git/ippl/build_openmp/_deps;
HDF5, H5HUT, GTEST, OPALX_LAPACK under /Users/adelmann/git/opalx/build_openmp/_deps.
IPPL itself was fetched fresh at the branch's default IPPL-3.5.0, not the older
modified IPPL3.4 tree in the main checkout. Dependency sources were not patched.
The automatically selected macOS27.2 SDK caused LLVM21/libc++ NAN/INFINITY compile
errors; selecting the existing OPALX build's26.2 SDK fixed them.

Recorded clean dependency revisions:
- IPPL b7e6bf631c98e4e9b6ea5054fcca29c39acce5e7
- Kokkos d9397f95a04a0334d327647e64ab7f1882ca0664
- KokkosKernels a77a71ebe3939db7f1d855e22511e605e08677ac
- Heffte 4d8d4597b479d1e4709a2b1b4cd7d8922600045f
- H5hut b5c74f760bc9919d409f46b5472e9eedf9a764d5
- GTest 6910c9d9165801d8827d628cb72eb7ea9dd538c5

## Decisions and remaining work

Host map construction/composition/analysis is serialized per rank. Caller-fixed
run order is the intended model, but existing ScopedMapOrder still temporarily
changes the legacy setting; initialization/freeze enforcement is a follow-up.
Shared cache growth, non-atomic TPS copy-on-write reference counts, and recovery
from allocation failure are unchanged restrictions documented in code-review.md.
Prepared evaluation owns immutable data and does not use host mutable caches;
callers provide disjoint workspace, valid memory and kernel lifetimes.
No GPU compiler/hardware validation or performance claim. Actual OPALX coordinate
adapters, element/field-map construction, linear-map/tune migration, nonlinear
analysis, batch tracking, aperture/loss handling and split space charge remain
future integration work.

Read/applied opalx-git-cli and the archived update-unit-tests/update-docs skills.
Read merlin6-build at the user's suggestion; its toolchain/diagnosis guidance
applies, but no Merlin6 SSH/Slurm job was needed for this local CPU build. Archived
skills are under /Users/adelmann/git/old-opal/opalx/.agents/skills.

## Follow-up audit — 2026-11-24

Audited current one-turn maps/tunes on committed source 34c835e96 at user's request;
no production code/API changes. New proposal: src/tps/docs/linear-migration-audit.md.
User clarified OrbitThreader constructs element maps; traced its actual builder.
Found two distinct map conventions: builder/OrbitThreader6D slopes+zeta+delta and
COF4D fixed-energy mechanical transverse momenta. Recommend first replacing only
LinearTransferMapBuilder's final unique-segment matrix product with first-order
context-bearing TPS composition; retain current finite differences, attachments,
metadata/diagnostics and matrix outputs. Then adapt COF final Jacobian/residual to
TPS for existing LAPACK eigenanalysis. Do not merge coordinate systems, replace
full-tune trajectory winding with eigenphases, or replace spectral analysis.
Detailed coordinate/chart/lifetime/provenance contracts and proposed tests are in
the audit report. Reran9 relevant current CTest targets including1/2-rank TPS
integration: all pass (/tmp/opalx-tps-map-audit-tests.log). Future migration tests
are proposed, not implemented. No PSI machine-map benchmark or GPU run.
Focused tps_docs regenerated with the audit included: passes, zero warning bytes
(/tmp/opalx-tps-map-audit-docs.log). git diff --check passes. Only this state file
and the new audit report are untracked; no source/CMake/test edits in this audit.

## Segment composition migration in progress — 2026-11-24

Authorized: replace only final builder composition with TPS; preserve finite-
difference/ray construction, add adapter/composition/ownership tests and run suite.
Original builder source saved to /tmp/opalx-tps-builder-before.cpp for exact
comparison of finite-difference construction. Plan: small host adapter with
mechanical slope charts and zero-constant first-order polynomials; compose unique
segments in reference order; extract existing matrix/diagnostics; targeted and
full unit tests, Doxygen and diff review. No pushes/commits requested.

Migration implementation now complete; full suite running. New
Algorithms/TpsLinearTransferMap.{h,cpp} creates mechanical first-order maps with
unit scales, boundary frame/time/momentum and retained reference slopes; coefficient
constants remain zero under the existing differential contract. Builder composes
only unique result.segments via composeSequence(order1), extracts the Jacobian and
retains original result matrices/diagnostics/element attachments. Entire builder
prefix before composition (including finite differences, ray tracking, boundary
selection and Richardson) compared byte-for-byte with saved source, excluding one
new include: unchanged.

Added6 adapter GTests in TestTpsLinearTransferMap.cpp, registered on1/2ranks;
cover all coefficients/evaluation, translated/rotated charts, reference low-parts
preservation, noncommuting dense6D composition, ambient orders0/1/4/EXACT restoration,
metadata mismatch/invalid inputs, fixed-plane return slopes and repeated owner
names/distinct traversal IDs. Added2 OrbitThreader GTests for analytic drift with
p0=2.3 and empty results, plus actual overlapping quadrupoles followed by a nonzero
ownerless electric-field tail. Independent dense-product oracle verifies every
segment contributes once. Existing test tolerances unchanged; new algebra checks
use2e-13 (scaled by max(1,|entry|) for builder), FD drift retains1e-7 for its existing
O(h^2) derivative error. Targeted1/2rank adapter + OrbitThreader executables all
pass. Opt-in PSI map benchmark skipped (external map not supplied).

Full OpenMP OPALX build passes (/tmp/opalx-tps-compose-full-build.log). Updated
public Doxygen contracts and a new opalx_segment_composition page; focused docs
include the adapter header/implementation and build warning-free (zero bytes).
Full CTest suite169 cases now running with OMP_NUM_THREADS=2 and existing local
MPI launcher flags; log /tmp/opalx-tps-compose-all-tests.log. No algorithms outside
this composition boundary, no eigensolver or device tracking changes.

## Segment composition migration complete

Full unit suite:169/169 CTest cases pass,31 TPS-labelled, OpenMP Release with
OMP_NUM_THREADS=2, OMP_PROC_BIND=false and the existing --oversubscribe --bind-to
none local MPI flags. One/two-rank adapter tests pass. All prior OrbitThreader
regressions remain passing with their original assertions/tolerances. The PSI
external-field-map machine benchmark remains opt-in/skipped.

Cleaned nodiscard warnings in exception tests with explicit (void) casts; rebuilt
and reran both changed1/2rank executables after this test-only cleanup: pass, no
compiler warnings in the final target build log. No production changes after the
full suite. Focused Doxygen with new adapter API and composition math page passes
with zero warning bytes; formatting and git diff --check pass. Final diff reviewed,
including exact construction-prefix comparison. No source changes to TPS core,
finite differences, interpolation, integration/event finding or Richardson.

Logs: /tmp/opalx-tps-compose-full-build.log,
/tmp/opalx-tps-compose-all-tests.log,
/tmp/opalx-tps-compose-final-targets-build.log,
/tmp/opalx-tps-compose-final-targets-tests.log,
/tmp/opalx-tps-compose-docs.log. New helper and tests are untracked working files
alongside the existing untracked handoff/audit files; tracked modifications are
CMake, builder composition/docs, map structure docs, TPS docs and OrbitThreader
regressions. No commits/pushes performed.

Limits: host construction/composition must be serialized and Kokkos initialized.
Boundary charts are now checked (mismatches are errors); no implicit frame/unit
conversion. TPS metadata rounds compensated references to double while original
reference structs retain both parts. Segment IDs are scoped to one builder result,
not globally unique across runs. Differential degree-one maps have zero constants,
not a complete absolute-coordinate tracker or closed-orbit proof. No GPU,
performance, new sanitizer or machine-convergence claim. Next separate stage is
4D COF/eigenanalysis adaptation; do not conflate its mechanical momenta with slopes.

## 4D COF-to-TPS eigenanalysis migration in progress — 2026-11-24

User authorized migrating the converged COF linearization to TPS for eigenanalysis,
keeping LAPACK and full tunes unchanged, with regressions/full unit suite. Prior
segment-composition work is still local and must be preserved. Plan: a 4D mechanical
adapter preserving reference/residual; a validated TPS overload delegating to the
existing LAPACK matrix overload; switch only CofCmd's eigenanalysis input; regression
parity/scaling/guards/runtime and unchanged full-tune winding tests. Original eigen,
OneTurnMap, ClosedOrbitSolver and CofCmd sources saved in /tmp/opalx-tps-*-before.cpp
for exact comparison. No commits/pushes requested.

4D implementation complete; full171-case suite running. Added
Algorithms/TpsClosedOrbitMap.{h,cpp}: snapshots converged solver coordinates,
finite residual and final matrix in a same-section mechanical(x,px,y,py) degree1
map, unit scales, p/(mc), no time reference. Rejects invalid data/status/forward
fixed-momentum launch. Added LinearMapEigenAnalysis TPS overload: validates exact
same-chart4D mechanical conventions, finite coefficients/order1, recovers physical
D*J_local*D^-1 and delegates to the untouched matrix LAPACK overload with original
physical Settings.scales. CofCmd now constructs this snapshot and analyzes it;
its fullTunes call, JSON/report inputs, fresh return and MPI broadcasts are intact.

New6 GTests in TestTpsClosedOrbitMap, registered1/2ranks. Cover nonzero reference/
residual, rotated section, ambient0/1/4/EXACT restoration, spectrum/classification/
phase-invariant eigenvector parity, normalization versus eigenanalysis scaling,
invalid charts/data and no new solver callback evaluations. Extended TestOneTurnMap
with analytic harmonic-ring closed-orbit->TPS->eigenanalysis regression: no new ray
advances, unchanged original matrix/reference/residual, identical full-tune output
before/after analysis; preserves3.41/2.72 integer/branch tunes versus0.28/0.41 phases.
Targeted4 executables pass, including old matrix-only eigenanalysis without Kokkos
initialization and the new MPI pair. No old assertions/tolerances changed.

Verified byte-identical original matrix LAPACK implementation and writeReport,
OneTurnMap.cpp(including fullTunes) and ClosedOrbitSolver.cpp. Full OPALX/OpenMP
build passes; focused Doxygen with new APIs/math page passes with zero warnings.
Logs /tmp/opalx-tps-cof-{build,full-build,targeted-tests,docs,all-tests}.log. Full suite
currently171 cases (prior169+two new test executables). Prior segment-migration
changes retained. No commits/pushes.


## 4D COF migration complete

Final full OpenMP Release suite:171/171 CTest cases pass (33 TPS-labelled), including
new single-/two-rank TPS COF regressions. Runtime57.97s with OMP_NUM_THREADS=2,
OMP_PROC_BIND=false and existing local MPIEXEC_PREFLAGS. New regression validates
full integer tunes3.41/2.72 unchanged while TPS eigenphases are0.28/0.41; no added
ray/callback work. No numerical tolerance changes; new eigenvector comparisons
are phase-invariant and eigenvalue comparisons use unordered sets. Pure matrix
analysis still works without initializing Kokkos.

Full build has no warnings/errors in /tmp/opalx-tps-cof-full-build.log. Focused TPS
Doxygen passes with zero warning bytes; new helper/API formatting and git diff
--check pass. Final exact comparisons confirm existing LAPACK matrix solver/report,
Newton solver and OneTurnMap.cpp unchanged; CofCmd differs only by new include and
its2-line TPS snapshot/analyze call (JSON/fullTunes/broadcast logic unchanged).

No production edits after final full test run. Changes remain local atop the prior
uncommitted segment migration; no commit/push. External PSI machine-map benchmark
remains opt-in/skipped; no GPU/performance or new sanitizer claim. Host TPS algebra
still requires serialization and active Kokkos. This4D map is a first-order local
affine approximation with finite closure residual, not nonlinear/canonical map
analysis or a fixed-time tracker. Next stages remain nonlinear map construction/
analysis and device batch tracking; no eigensolver replacement was attempted.

## Part 1 completion audit — 2026-11-24

No implementation changes. New report src/tps/docs/part1-completion-audit.md.
Findings: TPS currently remains a temporary composition/analysis bridge; segment
and combined storage are matrices, ownerless individual records disappear after
builder Result destruction, and owner query returns raw pointers into mutable
vectors. Recommended next task: persist an immutable complete TPS reference-pass
collection in OpalBeamline; one segment object shared by owner attachment handles
(per-owner ordinal separate), retain combined TPS map and compensated metadata;
pass-scoped IDs, clone/clear/recalc/swap/merge and runtime teardown tests. Published
segments must not own ElementBase pointers and form cycles. Main.cpp finalizes
IPPL without explicit map-store release, so persistent Kokkos allocation lifetime
must be designed/tested, not assumed.

Subsequent numerical task: replace builder's6x6 Gauss--Jordan/right-product and
hand-written determinant/canonical-form diagnostic through TPS/Kokkos. Preserve
absolute1e-18 pivot floor and unscaled infinity condition1e12 policy, including
correct norm when solving transposed system. TPS LU lacks determinant/condition
interfaces. COF pivoted QR is separate: Kokkos5.2 TeamVector pivoted QR exists but
its rank threshold/norm update differs; do not replace with LU or silently alter
rankTolerance/pivotRatio semantics. Retain LAPACK/full-tune/spectral algorithms
and active3D device geometry helpers. Commented distribution unit-matrix code is
not a runtime consumer. No active mapped-pass merge use found (call is commented).

Eleven relevant current CTest executables rerun: all pass, including1/2rank adapters,
field-map Solenoid fixture and TPS LU. Log /tmp/opalx-tps-part1-audit-tests.log.
Pending: validate report via focused Doxygen and final diff; no source/test edits
or commits/pushes in this audit.

Part1 audit complete: focused Doxygen regenerated with the new report, succeeds
with zero warning bytes (/tmp/opalx-tps-part1-audit-docs.log). git diff --check passes.
Only audit report/state documentation added in this turn; all prior source changes
preserved. Next implementation recommendation is storage/ownership/lifetime, with
6D solve/diagnostic cleanup kept as a separate numerics change before nonlinear work.

## Persistent TPS storage implementation — final validation
Goal: implement the recommended storage/ownership migration, keeping FD,
Richardson, solver and diagnostic arithmetic unchanged. Published immutable TPS
segments and complete pass belong to OpalBeamline; elements share segment handles
with separate attachment ordinals. Derive matrices for reporting only. Preserve
compensated reference metadata and ownerless intervals. Pass IDs are process-local
monotonic generations, deterministic for matching construction sequences across
ranks. Clear old results before enabled recalculation; retained snapshots survive
clear/recalculation until explicit map storage release/runtime finalization.
No source edits or tests yet for this task. Next: implement storage, publication,
lifecycle and regression tests, then build/full unit tests/docs/diff review.

Storage implementation now present: new Structure/LinearTransferMap.cpp, immutable
segment/pass APIs, construction-only draft matrix, shared owner attachments with
separate ordinals, staged validated publication on OpalBeamline, pass invalidation
and retained snapshot semantics, explicit Main release and fallback finalize hook.
Adapted existing numerical tests without tolerance changes. Added lifecycle
executable and selected overlap/ownerless regressions on two ranks. An initial focused
build/test run passed six CTest executables (storage lifecycle, MPI storage,
OrbitThreader, Solenoid and one/two-rank adapters). Further documentation/API cleanup
and fidelity/no-cycle tests added afterward, not yet rebuilt. Next: final build,
full CTest suite, Doxygen, diff review. Logs /tmp/opalx-tps-storage-*.log.

Final build completed successfully (no warnings/errors in storage-build.log).
Older RingMembership test used a default dummy map and append API; that injection
was removed, with populated clone coverage now in runtime storage tests. Final
source review restored an unrelated getReferenceReturnLength return signature.
Complete 173-case CTest run is active; new lifecycle and 2-rank storage tests and
OrbitThreader already pass. Focused Doxygen succeeds with zero warning bytes,
git diff --check passes. Only final test result/state update remains.

Storage migration complete: all 173/173 CTest cases pass, including the new
process-isolated lifetime executable and selected two-rank storage regressions.
Log /tmp/opalx-tps-storage-all-tests.log. Final build succeeded without warnings
or errors; focused Doxygen regenerated with zero warning bytes. Diff reviewed and
git diff --check clean. Source comparison against /tmp/opalx-tps-builder-before.cpp
confirms unchanged makeCenteredMap and Richardson/segment diagnostic arithmetic
(whitespace and attachment-ordinal-to-segment metadata rename normalized). No
tolerance changes. Last post-build edit was an ElementBase documentation comment.

Documentation: README, Structure/LinearTransferMap.h, builder/element/beamline/threader
API comments, new src/tps/docs/persistent-storage.md, audit status update and
Doxygen INPUT additions. Baseline untouched; no commit or push performed.
Limitations: serialized host access, process-local generation IDs assuming matching
build sequences across ranks, polynomial payloads revoked at explicit release or
runtime finalization; raw TPS copies made by callers have their own runtime lifetime
obligation. Direct field/geometry mutations require caller invalidation/recalculation.
No nonlinear tracking/GPU batch changes. Next Part1 migration: replace 6D right solve
and diagnostic kernels with TPS/Kokkos while preserving/reviewing pivot/conditioning
contracts; retain LAPACK/full-tune/Newton policies until their separate migrations.

## 6D numerical backend migration — active
Goal: replace builder Gauss–Jordan/inverse-product, determinant elimination and
canonical-form products with TPS/Kokkos. Preserve ray construction, Richardson,
1e-18 strict pivot floor and original infinity-norm condition limit1e12. Factor
D_in, not D_in^T, to retain original column-pivot semantics; use transpose Getrs
for D_in^T M^T=D_out^T. Condition computed by identity solves and norm(D_in)*
norm(D_in^-1), not a norm of the transposed problem. Backend rounding may differ
at exact policy boundaries; document/test explicit threshold examples. Preserve
singular determinant diagnostic zero rather than fatal error. No baseline edits.
Snapshot /tmp/opalx-tps-storage-builder-before-lu.cpp. Next: minimal TPS LU API
extensions, tested6D adapter, builder wiring, docs/full tests and diff review.

Implemented LU extensions and TpsLinearMapAlgebra adapter, removed old builder
6D kernels. Focused double-LU and1/2rank adapter tests pass. OrbitThreader exposed
one exact-equality comparison between legacy prod and TPS composition differing
by1ULP (2.7755575615628914e-17 at0.1493247883675909). Replaced this check with
independent long-double dot products and gamma_12*sumAbs forward-error bounds
for both implementations. No physical/FD tolerance changes. Exploratory std::complex
LU instantiation failed in existing Kokkos Getrf's scalar==int comparison; removed
that out-of-scope test, no backend patches or new complex-support claims.6D LU
regressions use double, existing complex matrix/vector coverage remains unchanged.
Next: final build, focused/full CTest, docs and diff review.

Final full build succeeds with zero warnings/errors. Doxygen succeeds with zero
warning bytes. Full176case CTest active. Independent source comparison confirms
ray construction/coordinate sampling and Richardson tableau/final segment matrix
assignment unchanged; only solve and diagnostics replaced. Finite input/output
rejection now explicit in adapter. Documentation in new linear-map-algebra.md,
Doxygen equations/API pages, storage/audit status and README updated. Diff review
finds no remaining invert6x6/prod/get_transpose/determinant kernel in builder.

6D migration complete. Final176/176CTest cases pass (38TPS-labelled), including
new1/2rank6D adapter tests, standalone LU regressions, OrbitThreader and Solenoid
tabulated-field-map coverage. Full run64.63s. Logs:
/tmp/opalx-tps-lu-full-build.log
/tmp/opalx-tps-lu-all-tests.log
/tmp/opalx-tps-lu-docs.log
Final focused Doxygen regeneration passes with zero warning bytes. Diff reviewed
and git diff --check clean. No commits/pushes, no baseline edits. Retained Newton
QR, LAPACK, full tunes, ray sampling and Richardson unchanged. Next Part1 decision
is the separate retained-Newton-QR numerical policy review; no nonlinear/device
tracking or performance validation performed in this migration. LU rounding near
policy thresholds can differ; exact policy values are documented and regression
tested. One accidental exact product-equality assertion now uses an independently
derived dot-product roundoff bound; no physics/FD tolerance widened.

## Part1 cleanup and accepted QR retention — active
User explicitly accepts retaining the existing4D COF Newton QR for Part1 and
requests final cleanup/documentation before their push and automatic CI regression
run. No push/commit requested for this step. Remove only confirmed unused legacy
compatibility/helpers: Algorithms/LinearTransferMap.h plus install list entry,
Matrix.h prod_matrix_vector and unused vector_t alias, commented Distribution
getUnit6x6. Preserve active3D geometry operations and6D construction/reporting
buffers. Rewrite completion audit as current implementation/acceptance inventory,
record QR/LAPACK/full-tune policies and CI/machine regression pending. Existing
176unit cases and focused Doxygen are the local validation baseline. Next edit,
full build/tests/docs, removed-symbol scan and diff review. Baseline untouched.

Cleanup applied: deleted unused compatibility header/install entry; removed unused
vector_t/prod_matrix_vector and commented getUnit6x6, plus unused direct Matrix.h
include in Distribution.h. Full source/test/CMake scan (all extensions, excluding
docs) finds no references to retired names/header. Active3D helpers and6D scratch
remain. ClosedOrbitSolver.h documents accepted QR retention; its implementation
and tests unchanged. Completion audit rewritten as current inventory with accepted
backends, removed API names, numerical limits and pending CI acceptance. Historical
first-migration audit explicitly marked historical. Related docs/README updated.
CI checked read-only: CPU Serial on non-draft PRs to master; OpenMP/smoke also
require smoke-compile-checks label. Smoke inventory is Drift-1-fromfile,
Drift-4-multi-emit-open, FodoCell-fromfile. No workflow/label/PR/network mutations.
Rebuild active (no warnings/errors so far). Next full176CTest and focusedDoxygen,
then record outcomes and final review; no commit/push requested in this step.
