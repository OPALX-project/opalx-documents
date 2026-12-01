# TPS / OPALX Part 1 handoff — 2026-11-24

## Current goal and status

Part 1 implementation and final cleanup are locally complete. The user explicitly
accepted retaining Newton QR, requested cleanup/docs, and plans to push and obtain
regression acceptance through CI. No commit, push, PR or workflow mutation was
performed. All current migrations remain in the working tree, based on initial
TPS integration commit 34c835e96. Preserve existing untracked source/tests/docs.
Checkout: /Users/adelmann/git/opalx-tps, branch:
692-add-tps-based-map-tracking-and-analysis-linear-migration-nonlinear-maps-and-split-operator-space-charge.
The standalone /Users/adelmann/git/opal-tps/baseline is untouched.

## Implemented scope and decisions

- TPS::tps is integrated in src/tps using OPALX/IPPL's Kokkos runtime and Kokkos
  Kernels; C++20. No second runtime/backend, no dependency-source patches.
- Builder retains FD rays and Richardson; order-one TPS composes unique segments,
  including ownerless field tails. Mechanical 6D chart=(x,xprime,y,yprime,zeta,delta).
- Beamline owns immutable complete TransferMapPass/combined polynomial; elements
  share segment handles with separate owner ordinals. Matrices are derived values.
  Metadata preserves full compensated references, axes, integrator and refinement.
  IDs are checked process-local generations, equal for matching per-rank builds.
- Validated publication stages allocations before swaps; invalid publication keeps
  current state. Enabled recalculation clears first, so failure leaves no current
  pass; retained old snapshots survive. Clones empty, swap follows geometry, merge
  and added occurrences invalidate. Direct field edits require caller invalidation.
- StoredTransferMap weak registry releases persistent payloads explicitly before
  IPPL finalize (Main.cpp), with a finalize-hook fallback. Handles/metadata can
  outlive teardown; polynomial/matrix access then throws. Raw TPS copies made by
  callers have separate runtime lifetime obligations. Host algebra is serialized.
- TpsLinearMapAlgebra replaces old 6D Gauss–Jordan/inverse-product, determinant and
  canonical-form products. Factor original D_in; transpose Getrs solves M D_in=D_out.
  Strict pivot floor 1e-18, original infinity-norm condition ceiling 1e12; equality
  accepted. Identity solves supply the inverse for condition measurement only.
  Singular determinant is diagnostic zero, not fatal. Nonfinite inputs/results
  explicitly rejected; scalar determinant overflow/underflow limits documented.
- COF's 4D mechanical chart=(x,px,y,py). TPS snapshot retains reference/residual;
  Jacobian delegates to unchanged LAPACK. Full-tune winding and spectral path kept.
- Accepted 2026-11-24: retain current 4D Newton pivoted QR. Relative rank tolerance,
  scaled(M-I), trailing-norm recomputation, damping and status policies unchanged.
  Replacing QR is a separate future numerical change, not a Part 1 blocker.

## Final cleanup and documentation

Removed unused Algorithms/LinearTransferMap.h plus install entry; canonical header
is Structure/LinearTransferMap.h. Removed unused global vector_t/prod_matrix_vector,
commented Distribution getUnit6x6 and unused direct Matrix.h include. Active 3D
geometry helpers and 6D scratch/report buffers remain. No compatibility requirement
for retired APIs. QR source/tests unchanged; header documents deliberate retention.
Completion audit rewritten as current inventory; original migration audit marked
historical. README, storage/numerical reports and focused Doxygen updated.
Authoritative status: src/tps/docs/part1-completion-audit.md.

## Validation and numerical findings

Final cleanup build succeeds without warnings/errors. All 176/176 CTest cases pass
(38 TPS-labelled), including 1/2rank adapters/storage, FD/Richardson, tabulated field
map, Newton statuses/damping, spectrum/full tunes and lifecycle/header checks.
Run 65.45s. Focused Doxygen zero warning bytes; generated HTML contains QR policy
and inventory. Markdown local links, removed-symbol scans, diff review and
git diff --check pass. No numerical tolerance changes in cleanup.
Previous LU migration exposed one-ULP exact dense-vs-TPS product mismatch at
0.1493247883675909. Both products now checked against independent long-double
six-term dots with gamma12*sumAbs roundoff bound. Physical/FD tolerances unchanged.
LU rounding near pivot/condition boundaries is not promised bitwise identical.
Exploratory std::complex LU instantiated an existing Getrf scalar==int compile
failure; no backend patch/new complex-LU support claim. 6D LU tests use double;
existing complex matrix/vector coverage remains. Generic LU support is backend-led.

Final logs (this host):
- /tmp/opalx-tps-part1-cleanup-{configure,build,tests,docs}.log
- Previous numerical migration: /tmp/opalx-tps-lu-{full-build,all-tests,docs}.log
- Snapshots: /tmp/opalx-tps-storage-builder-before-lu.cpp (before 6D cleanup),
  /tmp/opalx-tps-builder-before.cpp (before initial TPS composition).
- Full earlier handoff history: /tmp/opalx-tps-handoff-before-part1-cleanup.md.

## Reproduction

Reuse build_openmp. Release/OpenMP, LLVM 21 clang/libomp, gfortran, macOS 26.2 SDK;
IPPL 3.5.0, Kokkos/Kernels 5.2. Cache contains source-only clean dependency overrides.
CMAKE_OSX_SYSROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.2.sdk,
deployment 26.2; automatic 27.2 SDK caused LLVM 21 NAN/INFINITY compile failures.
MPIEXEC_PREFLAGS=--oversubscribe;--bind-to;none avoids local OpenMPI slot failures.

    cmake -S . -B build_openmp
    cmake --build build_openmp -j4
    OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j2
    cmake --build build_openmp --target tps_docs

HTML: build_openmp/docs/tps/html; warning log:tps-doxygen-warnings.log in build.
Root opalx_docs historically emits unrelated OPALX/IPPL warnings; only focused
TPS docs are claimed warning-free. Python: /Users/adelmann/.venv-h6/bin/python.

## Next step: user push / CI acceptance

Existing GitHub workflows unchanged. CPU Serial runs unit tests for non-draft PRs
to master. CPU OpenMP and Serial Smoke Tests also require smoke-compile-checks
label. Smoke cases: Drift-1-fromfile, Drift-4-multi-emit-open, FodoCell-fromfile.
A push alone without a qualifying PR does not trigger these PR-only workflows.
No CI result is claimed yet. User may commit/push/open or update PR next; pushes
require explicit authorization. Do not silently add labels/send external messages.
Record configured CI regression outcomes before closing acceptance. Opt-in PSI
COF benchmark not run locally; no machine convergence/performance/GPU claims.
Nonlinear analysis, GPU batch tracking and split-operator SC are later parts.
Fixed-run order enforcement and TPSDependencies.cmake consolidation remain deferred.

## Matched-distribution audit — active
User committed/pushed migrations as cd123a858878f2a89ae8dee96b5339ec7e8edaa2
and opened PR693. Issue692 implementation checklists and PR693 description updated
and read-back verified; issue stays open, CI acceptance pending, Parts2/3 unchecked.
Latest observed CI: clang-format failure; CPU Serial started. No CI fixes performed.
New user task: inspect OLD OPAL matched-distribution calculation and identify gaps
in current OPALX/TPS; audit only, no runtime implementation requested. Old source
located in /Users/adelmann/git/old-opal/opalx history before mini-version removal
b87ad34a5, parent f4da6582a17c1d6b7e8b6328d98c1ba15dedbfa1 (2023-06-01).
Extracted11source files to /tmp/opalx-matched-audit/legacy for read-only analysis.
Current checkout supports GAUSS/MULTIVARIATEGAUSS and contains only a stale
MATCHEDGAUSS comment; old regression input uses GAUSSMATCHED. Next trace old
SigmaGenerator/ClosedOrbitFinder/MapGenerator/RealDiracMatrix/Hamiltonian and
compare with current maps, covariance sampling and COF-to-TRACK handoff.

## PR693 clang-format check — active, matched audit queued
User asked to check clang during the matched-distribution audit. CI workflow
45374313039/job138376299887 fails on LinearTransferMapBuilder.cpp formatting.
Exact local formatter version21.1.8 matches CI. Fetched master into FETCH_HEAD
(single-branch checkout has no origin/master ref), used the same merge-base diff
scope. Of79PR C++ files,4fail: LinearTransferMapBuilder.cpp, CofCmd.cpp,
TestOrbitThreader.cpp, TestTpsLinearTransferMap.cpp. Formatted only those4; all79
now pass exact CI --dry-run --Werror. Backups /tmp/opalx-tps-clang-before.
No commit/push yet; next review diff, compile/test current tree, then return to
matched audit. Legacy complete Distribution wiring was removed at043ed743a
(2023-05-26); use its parent for full matched pipeline, not just pre-mini f4da.
Original SigmaGenerator/MapGenerator retained at f4da were already orphaned there.

Formatting fix complete: all79CI-scoped C++ files pass clang-format21.1.8;
affected targets rebuilt without warnings/errors and6/6focused1/2rank tests pass.
User explicitly authorized commit/push; committed only4formatting files as
d7ed5ed2e (Fix clang-format violations in TPS migration), pushed to existing
issue692branch/PR693. HANDOFF and matched audit work not included. CI rerun
verification pending. Return to original matched-distribution audit next.

Matched-distribution audit complete. Complete legacy reference is7c0e7a1520fe7bc2
bd33ecacd9922fbd94626a26 (2023-03-22), parent of043ed743a removal of Distribution
wiring (May2023). All11old audit sources now use that revision under
/tmp/opalx-matched-audit/legacy. New local report:
src/tps/docs/matched-distribution-audit.md (uncommitted, no runtime changes).
Legacy GAUSSMATCHED -> createMatchedGaussDistribution -> SigmaGenerator ->
ClosedOrbitFinder + quadratic Hamiltonian/ExpMap maps + moment-SC maps ->
RealDiracMatrix radial/longitudinal decoupling -> damped sigma iteration ->
Gaussian sampling and RINIT/PRINIT mutation. It is a linear moment/SC matcher,
not general nonlinear DA or PIC matching. Legacy reduced4D=(x,px,l,delta), unlike
current transverse4D COF=(x,px,y,py); full6D normalization/matchedSigma is missing.
Current foundations: COF/INITIALORBIT, first-order6D TPS maps and dense algebra,
LAPACK4D eigenvectors (scaled, not emittance-normalized), MultiVariateGaussian
full-covariance constructor/device sampler. Missing covariance solver/mode policy,
explicit chart/time/momentum conversion, finer matching-grid maps, moment-dependent
SC closure/fixed-point iteration, matched-result/input handoff and validation.
Sampler Cholesky needs positivity/nonfinite guards; finite cutoffs alter moments.
Legacy normalization uses beta*gamma(FMLOWE), pi and matching-energy conversion;
review units instead of copying. Old first guess singular at zero-current limit;
recommend stable transverse4D first with prescribed longitudinal data, then
coupled6D/SC matching. Do not claim a fully matched6D bunch from transverse match.
Existing5building-block CTests pass (MultivariateGaussian, COF solver, EV, OneTurnMap,
6D algebra). Logs /tmp/opalx-tps-matched-audit-{build,tests,docs}.log. Focused Doxygen
zero warnings, diff check clean; legacy matcher not built/run, no machine study.
Formatter CI for pushed d7ed5ed2e now SUCCESS. Full CPU Serial CI still to be checked
if needed; no explicit wait-to-completion requested. Issue692 and PR693 metadata
updates were previously verified. No new commits/pushes after formatting fix.

## CSCS failures: understand first — active
User suspends next development until CSCS failures understood. Investigation only;
no code edits authorized/performed in this turn. GitHub serial and formatter pass,
but external statuses cscs/openmp,mi300,gh200 all failure for d7ed5ed2e.
Jobs metadata under /tmp/opalx-tps-cscs-{arch}-jobs.json. GitLab REST trace endpoint
requires auth, but public job page advertises web_url+'/trace' JSON; fetched all
failed traces via that public endpoint, decoded text under /tmp/opalx-tps-cscs-*.log.
OpenMP+MI300 builds Debug/Release SUCCESS; all three unit configurations report
173/176 pass. Exactly TestTransferMapStorageLifecycle and tps.opalx_headers_forward/
reverse fail before main with missing libmpi_gnu.so.12 (Eiger) or libmpi_gnu_123.so.12
(MI300). They link OPALX/MPI yet bypass MPIEXEC/srun uenv (NO_MPI or raw add_test).
CUDA GH200 Debug+Release builds fail with2 compiler errors; tests skipped. Job
trace only summary, diagnostics submitted to my.cdash.org, retrieving there.
Regression jobs all43simulation processes return rc0 but regtest exits3; published
run.json being inspected to distinguish unit launcher failures from numerical
assertion differences. Current sources unmodified; HANDOFF and matched report
remain untracked. Next inspect CDash compiler errors and regression summaries,
verify test-launch chain, produce root-cause explanation before implementing.

CSCS root causes now confirmed from all failed traces and CDash:
- OpenMP/MI300 43/43simulation cases and403/403regression assertions pass. regtest
  exits3 solely because its included unit suite has the same3loader failures.
- CUDA CDash build4630501(Release)/4630502(Debug) reports exactly two instances of
  TestTPSIntegration.cpp:74: NVCC disallows extended host/device lambda enclosed
  in GoogleTest's private TestBody. Same file built as TestTPSIntegration/MPI.
  No TPS arithmetic error diagnosed. Public GraphQL query payload/response saved
  /tmp/opalx-tps-cdash-error-query.json and /tmp/opalx-tps-cscs-cuda-errors.json.
  Details https://my.cdash.org/builds/4630501/build (and4630502).
- Regression JSON summaries saved /tmp/opalx-tps-cscs-{openmp,mi300}-regression-run.json.
Explained root causes in commentary before changes. User requested fixing these
errors with understanding first; now implement only test infrastructure fixes:
move kernel launch out of GTest private body, route lifecycle/header tests through
normal one-rank MPIEXEC/srun/uenv helper. Preserve custom-main lifecycle semantics,
existing CTest names/count and all numerical assertions. No production math changes.
No new commit/push authorization assumed beyond prior formatting push.

Implemented only CI test plumbing after root-cause explanation:
- TestTPSIntegration.cpp: namespace-scope evaluatePreparedParticles helper owns
  the unchanged real Kokkos device lambda/fence. GTest body calls helper. Avoids
  NVCC private-TestBody restriction without skipping GPU execution/assertions.
- Lifecycle test uses standard add_opalx_test NUM_PROCS1 (no NO_MPI); its custom
  Kokkos ScopeGuard lifecycle and absence of MPI_Init remain unchanged.
- Both OPALX header coexistence tests use same normal launcher, with new optional
  CTEST_NAME helper arg to preserve executable AND CTest names/labels/timeouts.
Modified4tracked files only: unit_tests/{tps/TestTPSIntegration.cpp,tps/CMakeLists.txt,
Algorithms/CMakeLists.txt,cmake/AddOPALXTest.cmake}. No production math/tolerance edits.
Full build passes with no warnings/errors. Generated CTest JSON confirms all3
formerly direct tests are mpiexec -n1 plus normal launcher flags; count remains176.
All79PR C++ files pass exact clang-format21.1.8. Full176CTest run active. Logs:
/tmp/opalx-tps-cscs-fix-{configure,build,tests}.log and
/tmp/opalx-tps-cscs-test-manifest.json. Real CUDA/CSCS revalidation still requires
remote CI after publication; this macOS OpenMP build cannot validate NVCC itself.
No commit/push yet for these changes. Matched-distribution work remains held.

Local CI-plumbing validation complete:176/176CTest pass, including formerly bare
launch3tests and1/2rank TestTPSIntegration. Full build no warnings/errors, all79
PR C++ files clang-format21.1.8 pass; git diff --check clean. Names/count preserved
and generated commands verified. No local NVCC/CSCS runtime, so CUDA compilation
and CSCS uenv correction must be confirmed by remote rerun. No production code
or numerical tolerances changed. Four test-infrastructure files remain modified,
no commit/push performed for this fix. Hold matched development until CI accepted.
Useful evidence URLs: CUDA CDash https://my.cdash.org/builds/4630501/build and
https://my.cdash.org/builds/4630502/build; OpenMP test job18315864089 andMI300
job18315861533 under their existing public GitLab project paths in /tmp jobsJSON.
Regression43simulations/403checks pass on BOTH OpenMP andMI300; failedunit3
launchers alone cause aggregate regression job failure. Ready to explain and
publish only if authorized. CurrentHEAD remains d7ed5ed2e.

## GH200 remaining runtime failures — active
User reports latest GH200 still failing. HEAD now d1120f75578cac42916cc0cdf182729a622d08ac
(user committed prior test fixes). OpenMP+MI300 CSCS statuses now SUCCESS. GH200
Debug/Release compile SUCCESS (previous NVCC lambda issue fixed); all3unit runs
fail26standalone TPS cases before main: missing libcudart.so.13. Existing150 tests,
including former3OPALX loader tests and device integration, pass. Public logs:
/tmp/opalx-tps-gh200-latest-18335860860.log (Release1rank),18335860859(Debug),
regression18335860862. Latest jobsJSON /tmp/opalx-tps-gh200-latest-jobs.json.
CDash builds4632715/4632716/4632718; pipeline3110452825.
Prior launcher fix too narrow: TPS::tps-only binaries also need CUDA/uenv.
User explicitly says: "just check how the other tests are running, do not invent
new launch pattern". Confirmed existing add_opalx_test SOURCES/ARGS/NUM_PROCS/
CTEST_NAME pattern. NO NEW LAUNCHER FUNCTIONS OR HELPER EXTENSIONS. Next route
all remaining TPS tests/examples (including param variants) via existing helper
unchanged. Keep176CTest names, arguments, labels/timeouts; existing SOURCES reuse
may create extra test executables. Test-only linkage follows standard OPALX tests;
production TPS::tps library and standalone baseline remain independent/untouched.
No tracked edits yet in this turn; only HANDOFF update. Need source review, generated
command inventory showing no bare TPS tests, full local build/tests, formatting.

GH200 fix follows user's existing-pattern constraint: changed ONLY
unit_tests/tps/CMakeLists.txt. All runtime TPS cases now use existing
add_opalx_test unchanged (SOURCES/ARGS/NUM_PROCS1/CTEST_NAME). No new launcher,
registration function or helper extension. Parameter variants use same SOURCES
pattern as existing MPI tests; a few extra executables compile the shared source.
No production library, math, tolerance or CI workflow changes. Compile-only
independent tps_header_checks still links only TPS::tps; runtime tests use normal
OPALX test linkage. Standalone baseline untouched.
Generated before/after manifests under /tmp/opalx-tps-gh200-tests-{before,after}.json
prove all176CTest names, args, labels, timeouts/working directories preserved;
exactly26commands changed from bare binaries to normal one-rank launcher, all150
other commands unchanged. GH200 published regression JSON confirms43simulations
and403/403checks PASS; unit150/176 leaves aggregate failed. Source JSON saved
/tmp/opalx-tps-gh200-latest-regression.json.
Build active, then full176CTest and final diff review. No commits/pushes for this
new fix yet. HEADd1120f755, only tracked change unit_tests/tps/CMakeLists.txt.

2026-11-24 launcher fix completed and published:
Full build passed; all 176/176 local tests passed (38 TPS-labelled cases),
68.02 seconds. Logs: /tmp/opalx-tps-gh200-runtime-{build,tests}.log.
Diff reviewed; git diff --check passed. Committed only unit_tests/tps/CMakeLists.txt
as d6b43dc9b0d84c7b2abde995647ca367fe32f203:
Use standard OPALX launcher for all TPS tests.
User explicitly authorized commit and push. Push succeeded to existing issue692
branch. PR693 head verified equals the new commit. At immediate verification,
GitHub reported no checks yet; GH200 validation remains pending remote CI.
Untracked HANDOFF-TPS.md and matched-distribution-audit.md remain uncommitted.

2026-11-24 MATCH (#694) emission/generation source audit at d6b43dc9b:
Read TrackCmd, TrackRun beam/source setup + restart, ParallelTracker launch,
EmissionSource, SamplingBase and MultiVariateGaussian constructors/generation/emission.
No production changes or new test execution: source/design review only.
Findings: preserve BEAM -> source list -> EMISSIONSOURCE -> DISTRIBUTION -> per-source
sampler pipeline; resolve MATCH per beam/source without mutating registry distribution.
Current INITIALORBIT is one fresh beam, no spectral path, no pending emitter; source
T0>0 is a delayed one-shot even with EMITTED=false. Global orbit handoff cannot be
applied silently to BEAMS. Multiple source centroids add between-source covariance.
Offsets are applied after sampling, before orbit frame placement; initial conservative
support one initial source/beam, EMITTED=false, source T0=0, NONE emission model,
zero EKIN and offsets, positive NPARTDIST; validate early. Nonzero COF time differs
from source injection timing and must be kept distinct. Keep ordinary paths unchanged.
MULTIVARIATEGAUSS covariance ctor drops Distribution pointer; setter updates cov only,
not sigmas used for truncation. Extend source-aware setup coherently rather than use
raw full-cov ctor/setter blindly. Distribution setDist reconstructs sigmas/correlations
per source. MATCH 4D only owns transverse block; allow explicit longitudinal inputs;
reject competing transverse and unsupported transverse-longitudinal correlations.
Existing NPARTDIST=0 count fallback appears only allocation-side; sampler sees zero,
then mean divides by requested count. Require positive explicit count for initial MATCH
examples/tests and test separately; no runtime reproduction claimed. Macrocharges
come from BEAM and NALLOC; do not derive from matching emittances or duplicate counts.
Tests needed: full BEAM/SOURCES input pipeline, shared-distribution isolation, early
emission/multibeam/restart rejection, offsets/time policy, particle/charge accounting,
4D+longitudinal covariance assembly, source-aware sampler config and MPI covariance.
Issue #694 still needs these audited integration constraints incorporated if authorized.

2026-11-24 user authorized #694 update; completed and exact body readback verified.
Issue now explicitly limits initial feature to exactly one bunch in a RING,
one beam/source, fresh initial generation without emission/delay/source offsets.
Added integration findings, covariance ownership/longitudinal rules and full input,
MPI count/charge/covariance, rejection, restart and ordinary-path regression tests.
No implementation changes; work remains separate from #692 / PR693.

2026-11-25 documentation relocation: user requested all conversation Markdown
under /Users/adelmann/git/opalx-documents/prs/693 and subsequent notes there.
Loose handoffs, matched-distribution audit and temporary drafts moved; source
documentation copied as archival snapshots while originals remain for Doxygen.
README.md inventories original locations. All transferred contents byte-verified.
No code changes, commits or pushes.

2026-11-25 user authorized archive src/tps/docs, delete, commit and push.
Archived all 8 files byte-for-byte, retained existing matched audit archive.
Removed source docs; moved Doxyfile template unchanged to cmake/Doxyfile.tps.in
and updated CMake/README. Configure + tps_docs passed; zero Doxygen warnings;
diff check passed. No runtime changes/tests rerun. Commit b0e8ebec4 pushed;
remote branch SHA verified, source working tree clean. PR API initially stale.

2026-11-25 TPS exceptions/copyright cleanup implemented, not committed/pushed.
See exception-migration.md here for design/files/tests and limits. Removed local
Error.hpp/Copyright.readme; root NOTICE retains exact attribution; OPALX exception
types shared through opalx_exceptions, plus Utilities/SingularMatrixError.h.
173/176 full-suite cases passed; remaining3 pass after test-expectation corrections
in focused rerun (includes two ranks). Build/Doxygen/format/diff checks pass.
No production code changes after full run, no numerical tolerance changes.

2026-11-25 user authorized formatting/commit/push. Published exception cleanup
97c11a730 and separate root-style formatting69b06d904. Removed src/tps and
unit_tests/tps formatting overrides;44changed C++ files exactly formatter output.
Final full build and176/176 CTest pass69.02s, Doxygen zero warnings; working tree
clean; PR693 head verified. Details/logs in formatting.md in this directory.

2026-11-25 user requested removal of NOTICE. Deleted root NOTICE, changed
TPS/shared singular exception header references to LICENSE, removed NOTICE from
install rules, corrected README. No runtime changes. Diff check passed; CMake
configure log /tmp/opalx-tps-remove-notice-configure.log. Not committed/pushed.

2026-11-25 removed duplicate TPS example programs after coverage audit.
Added raw-composition analytic Jacobian assertions to workflow_algebra; map_context
verifies construction without global-order setup. Existing prepared_map/integration
cover device example. Both Doxyfiles reference unit-test snippets; API class docs
render verified snippets. All173/173tests pass (35TPS; includes two ranks), build
and Doxygen/format/diff checks pass. No commit/push. Previous NOTICE deletion
remains uncommitted. Details in examples-consolidation.md here.

2026-11-25 user authorized commit all pending source changes and push.
Committed NOTICE removal and example consolidation as7f8fe06a4
(Consolidate TPS examples into documented unit tests). Push succeeded; PR693
head verified7f8fe06a48d0fab3d439002ac71793803cd115c6; source working tree clean.
Validation:173/173CTest pass68.79s, Doxygen zero warnings, build/format/diff pass.
