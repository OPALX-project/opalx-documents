# PR693 review fixes — 2026-11-25

Goal: finish all six correctness fixes, full unit suite, push and reply to Michailis.
Explicit push and review-reply authorization is present. All six commits pushed and seven review replies posted/read back.
Performance follow-up: https://github.com/OPALX-project/OPALX/issues/696.

Six separate commits (all focused regression tests pass on one and two ranks):
1. f4cf4d856 — coalesce boundary states before map construction, preserve positive spans.
2. bf4f405fc — value-owned cache traversal snapshots survive shared cache growth.
3. 0098e8286 — detach scalar division coefficients and freeze aliased divisor.
5. c466974f7 — resolve EXACT substitution to finite degree, handle constant outer maps.
6. c68043ab6 — transactional scalar stream extraction including zero-variable constants.
7. 9c134924d — transactional vector extraction into sized, validated temporary.

Changed files: LinearTransferMapBuilder.cpp/.h, Tps.hpp, VpsMap.h, Vps.hpp,
TestOrbitThreader.cpp, Algorithms/CMakeLists.txt, TestTPSIntegration.cpp.
No baseline edits or numerical tolerance changes. Boundary test uses Richardson level 1
because level 0 has expected finite-difference longitudinal truncation error.

ASan limitation: instrumented executables compiled but timed out without output,
inside the sandbox and in an approved outside-sandbox direct run. Neither a local
sanitizer reproduction nor a successful sanitizer validation was obtained. Ordinary
fresh-cache numerical regressions pass on one/two ranks. Do not claim ASan passed.

Completed: full build succeeded; all 173/173 CTest cases passed (35 TPS-labelled),
including one- and two-rank tests. TPS Doxygen builds with zero warnings; all changed
C++ files pass root clang-format and range diff whitespace checks. Full diff reviewed.
Logs: /tmp/opalx-review-final-{build,tests,doxygen}.log.

Pushed six commits; remote branch and PR head verified as
9c134924defb5b7a87186cce3d2c26c343790637. Working tree clean.
Seven replies posted and fetched individually to verify exact bodies and parents:
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700542064 (original comment 4696534292)
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700542419 (original comment 4696565788)
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700542730 (original comment 4696577702)
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700543085 (original comment 4696600890)
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700543383 (original comment 4696619346)
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700543768 (original comment 4696630416)
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4700544075 (original comment 4696588785)

Each correctness reply includes its full commit hash and validation; performance reply links #696. Cache reply explicitly states the ASan limitation. No sanitizer pass claimed. No remaining work for this request.

Process cleanup follow-up (2026-11-25): process inspection found four orphaned
ASan reproducer processes from this task (PIDs 7820, 9107, 9155, 9468), each
consuming about one CPU core despite the earlier timeout reporting. Sent SIGTERM
to these four task-owned processes and verified they are gone. No OPALX simulation,
MPI launcher, unit-test suite or build was running. An idle user JupyterLab
process for FFA26_OPALX.ipynb remains untouched. ASan is still unvalidated.

Coverage audit follow-up (2026-11-25): CTest inventory confirms 35 TPS-labelled
registrations: 27 under unit_tests/tps and 8 Algorithm integration registrations.
These include repeated executable runs for MPI, dimensions and include order;
they are not 35 independent algorithms. Full-suite TestOrbitThreader adds relevant
unlabelled builder checks. Latest full result remains 173/173, 35 TPS-labelled.
No measured source coverage: Release/OpenMP, OPALX_ENABLE_COVERAGE=OFF,
CUDA/HIP disabled, no gcda/gcno/profraw/profdata artifacts in build_openmp.
Functional coverage includes algebra/truncation/cache/index/storage/iterators,
map context/composition/Jacobians/streams, LU and linear diagnostics, prepared
kernel evaluation and MPI integration. Gaps: explicit positive-order coefficient
oracles for tan/sec/csc/tanh/integer pow; systematic randomized nonlinear property
checks; broad high-order 6D nonlinear workloads; actual GPU execution unverified
by this local run. Recommend source line/branch coverage to direct additional
numerical tests before larger nonlinear feature work. No source changes made.

Active coverage measurement (2026-11-25): user requested line/branch coverage.
Plan: isolated build_tps_coverage, LLVM21 source-based coverage at -O0; replay
baseline compile commands for TPS, all seven OPALX units with TPS dependencies,
and the 35 TPS-labelled CTest registrations plus full TestOrbitThreader. Reuse
uninstrumented external dependencies and other OPALX objects; preserve original
CTest launchers, arguments and test working directories. Use per-process/module
profiles for MPI, aggregate all executables, filter report to src/tps, document
uninstantiated-template limitation and unmapped headers. No production edits.
Reproducible driver and reports go in prs/693/coverage; no push requested.

Coverage progress: first isolated run passed 36/36 but LLVM reported 1339 zero-hash
inline-function mapping conflicts. Reverse binary ordering changed MapContext
coverage, so initial totals MUST NOT be used as final results. Investigated with
llvm-cov --dump; no nonzero-hash mismatches. Retrying all instrumented compilation
with -femit-all-decls to eliminate unused-inline dummy mappings. A compile/link
trial succeeded. Active directory build_tps_coverage_emitted, session 33403;
log /tmp/opalx-tps-coverage-emitted-driver.log. Driver updated in prs/693/coverage.
Next: require aggregation-order-independent results, investigate any remaining
warnings, then export per-file CSV/HTML/summary with missing-template caveat.

Coverage measurement COMPLETE: accepted build_tps_coverage_emitted uses LLVM21
source-based instrumentation and -femit-all-decls. All 36 relevant CTest runs
passed; all 41 expected MPI-rank/process profiles present. Zero mapping warnings;
reverse binary ordering gives identical per-file and total summaries.
Mapped TPS lines 2082/2176 = 95.680147%; branch outcomes 791/924 = 85.606061%.
Uncovered mapped lines 94; branch outcomes 133. Production working tree remains
clean. No production source/test changes, commits or push for this measurement.
Report, CSV data, uncovered-line list, metadata, tests log and reproducible drivers
saved in prs/693/coverage. Annotated HTML and raw profiles stay under isolated
coverage build. Coverage is for mapped code: five never-instantiated math functions
(pow/tan/sec/csc/tanh) absent from denominator. GPU execution not measured.
Initial build_tps_coverage results were rejected due aggregation-order dependence;
only build_tps_coverage_emitted/coverage-report.md totals are accepted.

Active 2026-11-26: user asked to investigate CDash warnings. Latest dashboard
API date is 2026-11-25. Latest PR693 builds use build-9c134924, all 173 tests pass.
GH200 Release 4638587 has 46 records (44 Debug 4638592), master GH200 has 2.
Initial diagnostic families: SliceIterator GCC aggressive-loop-optimization UB
warning; many KokkosKernels __host__/__device__ warnings from std::complex kernels;
two existing SpaceCharge warnings. Other platform details and full context pending.
CDash now uses Vue/GraphQL; /api/v1/viewBuildError.php is absent. Read GraphQL
POST /graphql (GET is forbidden); discovered actual query from build page JS.
Saved index /tmp/opalx-cdash-index.json and GH200 Release warning JSON
/tmp/opalx-cdash-warnings-4638587.json. Next compare latest PR693 vs master
records, trace source, assess fix and required tests. No source edits authorized
or performed for this investigation yet; notes/artifacts in prs/693/cdash-warnings.

CDash warning audit completed 2026-11-26; full evidence and report in
prs/693/cdash-warnings/warning-audit.md. All latest PR693 backend/rank variants
pass173 tests. GH200 R46/D44 records =42 complex host/device warnings,2existing,
plus Release iterator warning+note. OpenMP Release also hasiterator warning.
MI300 unusedA0 is upstream Getrf code, with2instantiation notes. Existing GH200
configurewarning is IPPL CMP0155 OLD, sameonmaster. Manycounts50 hitCTestsdefault
limit; donotinterpretmatchingtotalsasno newwarnings. Minimalactualiterator sort
passesGCC15 -O3withnowarning; matchingGCC13.5 notavailable, so falsepositive
notproven. No production edits/commits/push. Next recommendation: Kokkos-facing
complex typepolicy/conversions with numericalsemantics tests andGPUcompile;
matchingGCC13 optimizedsortinvestigation; narrowupstreamfixesforGetrf/IPPL.

Active task 2026-11-26: fix CUDA complex kernel mismatch, regressions, all unit
checks; then investigate iterator warning specifically with GCC13. No push or
commit requested for this task. Starting tree clean at 9c134924d.
Design: require Kokkos::complex for complex Vector/Matrix kernel scalars and reject
std::complex at the container boundary; retain host-only Tps<std::complex> support.
Preserve bilinear dot, conjugated magnitude, plain transpose and matrix product.
Extend supported complex LU to use ADL abs so Kokkos scalar compiles. Tests cover
float/double complex values with nonzero real/imaginary parts, analytic dot/norm,
scale/axpy/transpose/GEMV/GEMM/solves; compile-time rejected std complex containers.
Docker daemon is available for a GCC13 container after full host tests pass.
No native GCC13 or CUDA toolkit established locally. Existing CTest launch policy
must remain unchanged; docs continue in prs/693.

Complex fix implementation complete, full verification in progress (session98825):
new src/tps/KernelScalar.hpp excludes std::complex; Vector/Matrix static assertions
reject unsupported scalar types without constraining their forward declarations
(which would break host Tps<std::complex> declarations). LinearSolve uses ADL abs
for Kokkos::complex. Updated Doxygen and snippet reference. Extended existing
kokkos_linear_algebra test for float/double complex dot/norm/scaled norm, copy
isolation, empty vectors, axpy/scale, GEMM/GEMV, plain transpose, pivoted LU,
vector/matrix normal and transpose solves, inverse/determinant/infinity norm.
NVCC regression source promotes 20011/20013/20014/20015 to errors; no suppression.
Added one/two-rank complex dot/norm integration case. Focused3/3 pass. Explicit
negative compilation of all four stdcomplex float/double Vector/Matrix instantiations
rejected with intended messages (/tmp/opalx-complex-type-rejection.json).
Initial constrained-class build failed on legacy forward declarations; corrected
using class-body assertions. Latest full build succeeded. No tolerance changes
for pre-existing tests; new float/double complex comparisons use64machineepsilon.
Full173 tests running; only Doxygen comments changed after compilation.
Docker available; GCC13 investigation still pending until tests pass.

Full complex-fix validation passed:173/173 CTest cases, including MPI1/2, 35TPS.
Build/logs /tmp/opalx-complex-full-{build,tests}.log; focused3/3; Doxygen0warnings
/tmp/opalx-complex-doxygen.log; clang-format and whitespace checks pass. Now
investigating iterator underGCC13; DockerCPUimage compiler probe andgcc13.5.0
manifest query active. No source iterator edit. CUDA/NVCC compilation still needs
CI/toolchain; guarded pragma makes original host/device warnings hard errors there.

GCC13 investigation: downloaded official gcc:13.5.0 LinuxARM64 image; GCC13.5.0
confirmed. Raw production modern_storage.cpp compile with actual TPS/Kokkos headers
reproduces exact overflow warning at iterator214 and equality204. Independent
static-array minimal example doesnot reproduce. Actual-test compile warnsatO2/O3,
notO0/O1. Disablinginlining or treeVRP removeswarning; -fno-strict-overflow doesnot.
Plainstd::sort alsowarns; equivalentposition-first equality variant alsowarns.
Actual originaliterator stress passes2040cases at-O3 and2040underUBSan, including
0/1/4/15/16/17 andlargersizes,6positive/negative strides,20patterns,canaries.
Copiedposition-firstvariant also passes; thisisnotappliedtoproduction.
Evidence suggestsGCC13optimizationdiagnostic; falsepositive notformallyproven.
Artifacts/scripts in prs/693/cdash-warnings/gcc13; no iterator productionedit.
Experiment session26390 completed exit0. Next write completed complex-fix and
iterator findings reports,finaldiffreview,confirmnoremainingtaskcontainers,report
CUDAcompilervalidationpendingCI. Do notpush/commitwithoutnewrequest.

Task COMPLETE 2026-11-26: complex mismatch fixed locally, six source/test files
including new KernelScalar.hpp; all173unitcasespass andDoxygen0warnings. Focused
3/3, negativecompiles4/4; numericalsemanticsdocs/testsupdated. No productioniterator
changes. GCC13.5LinuxARM64 investigation reproducedwarning onactualtest andcompleted
controlledcompilerexperiments +2040originaliteratorcases atO3 and2040UBSan cases,
allpass. No actualruntimedefectfound; optimizerfalsepositive is an inference only.
Reports: prs/693/cdash-warnings/complex-kernel-fix.md andgcc13/iterator-investigation.md.
Rawlogs/scripts/results beside reports; no remainingtaskcontainers. Source diff
reviewed, formatter/whitespacechecks pass. No commit/push requested orperformed.
Remaininglimit: patchedcode notcompiled/executedwithCUDA/HIP; existingGPUCI must
validateafterpublication. Nextiteratorstep smallercompilerreproducer/upstreamGCC
investigation, ratherthan speculativeproductionchange. Initialconstrainedclass
attemptwasreplacedwithbodyassertionstokeepTPSforwarddeclsvalid.

2026-11-26 publication authorized and COMPLETE: complex-kernel fix committed as
2a2fb95e7952bff34feb8d43c2fad286ca033185
Use Kokkos complex scalars for TPS linear algebra. Pushed existing PR693 branch;
remote branch and PR head both verified at this SHA, working tree clean. Confirmed
no changes to SliceIterator.h or modern_storage.cpp in commit. Full173 local tests
already pass, no code changes since validation. CUDA/HIP CI validation pending.

2026-11-26 warning follow-up: checked newest CDash + exact-SHA GitHub statuses.
New OpenMP builds4638948/49/57 and MI300Release4638966/70 all pass173 tests.
OpenMPDebug14 signatures identical pre-fix; Releaseiteratorwarning remains by
explicit instruction. MI300Release raw paths confirm2a2fb95e, captured signatures
match pre-fix: upstreamunusedA0+2notes, oldOPALX warnings. Totals50 arecapped.
GH200 newresults notyetposted; visibleCUDA46/44 records belong9c134924 and are
pre-fix. SHA2a2fb95e statuses OpenMPsuccess, GH200pending, MI300pending. No code
edits orpush. Snapshot/report in prs/693/cdash-warnings/after-2a2fb95e7.
Do notclaimCUDAvalidated orfullHIPpipelinecomplete; iteratorunchanged.

2026-11-26 GH200 results COMPLETE: current build paths confirm2a2fb95e. Builds
4638984(Release1),4638983(Release4),4639007(Debug1) eachpass173/173,zeroerrors.
Compilerrecords46->4Release,44->2Debug;all42complexCUDAwarningsgone. Remaining
Release:iteratorwarning+note andtwoexistingSpaceChargewarnings; Debug:SpaceCharge2.
ConfigurewarningIPPLCMP0155OLD persists. Exact-SHA GitHub CSCS OpenMP,MI300,GH200
statusesallSUCCESS;newMI300Debug4639006 passes173 too. This supersedes earlier
pendingGPUvalidation notes. Updated complex-fix and follow-up reports withrawdata.
No source edits/commit/push; iterator remains unchanged peruserinstruction.

2026-11-26 correction from optional-IPPL question: production FFT2D5 comparison
backend was already removed in25f742689 (Nov7). CurrentFFT2D5FieldStorage:103
alwaysconstructsFFT2D5Poisson. Old macro nowonly17testdirectives,undefinedinbuild,
so nativeelsebranchesexecute. Earlierdescriptionofactiveoptionalbackend andhelper
#if-guardrecommendationwerewrong. Correctcleanup isdeleteobsoleteIPPLtestbranches
andunusedexpectPotential/PhiValue, preserveallnativechecks. No sourceedits made.
Details/history in prs/693/cdash-warnings/fft2d5-legacy-backend.md.

Active 2026-11-26: user requests signed/unsigned SpaceCharge warning fix, then
iterator discussion. Production iterator remains unchanged. Starting tree clean
at2a2fb95e7. Changed only TestFFT2D5Parallel.cpp: unsigned local-z loop matches
IPPL size_t length; explicit conversion for the existing int-based global test
oracle (fixture has16planes). No tolerance/solver changes. Target build and
registered one-rank test active; next replay same CTest launcher on2/4ranks,
format/diffcheck and discuss iterator evidence/options. No commit/push requested.

Signedness fix COMPLETE locally: only TestFFT2D5Parallel.cpp modified, loop now
size_t and explicit bounded int conversion for16-plane oracle. Target build and
registered1-rank test pass; sameCTestlauncher replay on2/4ranks passes. Explicit
Clang -Werror=sign-compare syntaxcompile passes. Formatter/whitespace/diff review
pass. Logs /tmp/opalx-spacecharge-signedness-{build,tests,2-ranks,4-ranks,warning-check}.log.
No commit/push requested. No solver/tolerance/iterator edits.
Iterator discussion audit: no TPS column-API production callers found outside
Array2D.h. The two additional getColumn references belong to unrelated
AbstractObjects/Table and Expressions/AColumn (different class/signature). SliceIterator only
usedbythatlegacycolumnAPI andtests. Production Matrix operationsuseKokkosViews.
Given userdoesnotrequireoldAPIcompatibility, recommendretiringunusedcolumniterator
andunusedcolumnhelpers ratherthanmodifyingiteratorforanunprovenGCC13bug; retain
storage/indexvalidationandrequiredcolumnoperationsusingKokkossubviews. Proposal
only, notimplemented. PreviousGCC13warning/stresstestfindingsstillapply.

Active2026-11-26: user authorized removal of unused TPS column iterator/classes
and helpers, clear documentation; then explicitly asked to document in commit.
This replaces priorinstructiontoleaveiteratorunchanged. Plan: separatecommitfor
alreadyvalidatedsignednessfix; removalcommitwithrationale,APIreplacement andtests.
RemoveSliceIterator.h,col_iteratoraliases,col_begin/end,getColumn/putColumn/
swapColumns; keep unrelatedrowAPI. Replaceiterator-onlytestwithcolumn_views test
forKokkossubviews (mutable/const,stride,copy,emptyshapes),retaincheckedindex/storage
tests. Documentborrowinglifetime,callerbounds andstridedcolumnusageinDoxygen and
commitmessage. RemoveoldSTLsort-onlytest. VerifyGCC13originalwarninggone,fulltests,
Doxygen,format/diff. No push authorized for this removal task.

Iterator removal implemented: deleted384-lineSliceIterator.h andlegacycolumnAPI
fromArray2D, removediterator-onlytests/assertions, replacementcolumn_views checks
mutable/conststridedsubviews,deepcopies,aliasing/non-aliasing,empty/single-row shapes.
Array2DDoxygen documentsAPIremoval,subviewexample,borrowedlifetime andcallerbounds.
Focused3/3pass. GCC13.5ARM64 compile ofmodern_storage andnewcolumn_views passes
with-Werror=aggressive-loop-optimizations; logs/results gcc13/removal-*. No warning
suppression. InitialnewtargetrequiredCMakeconfigure; initialtestusedoldstride_0()
API,correctedtoKokkos5stride(0). Latestfocusedbuildtestsallpass. Fullbuild+173tests
+Doxygenactive session32577; logs /tmp/opalx-column-removal-*. Signednesscommit
276d460c0 alreadycreated locally; removalcommitpendingfinalvalidation. No push.

Iterator removal task COMPLETE and committed locally. Removal 630f881766d8a50b99d801daebddeaba9c9ffc35;
signedness 276d460c03e45fda2d894402a7384a1e1125fd55. Full173/173 tests pass (35TPS inclMPI), focused3/3,
GCC13.5ARM64 warning-as-error compilechecks pass, Doxygen0warnings, format/diffpass.
RemovedcolumnAPI/classes; supportedKokkossubviews documentedwithtestedexample,
constness/lifetime/bounds. Commitbodyexplicitlydocumentsrationale andvalidation.
Cleanworkingtree, branchahead2, no pushrequested/performed. Report andlogs in
prs/693/cdash-warnings/column-iterator-removal.md. All authorizedworkcomplete.

2026-11-26 push explicitly authorized and completed: signedness276d460c0 and
iterator removal630f88176 pushed toexistingPR693 branch. Remote andPRhead verified
at630f881766d8a50b99d801daebddeaba9c9ffc35; workingtreeclean. Full173tests passed beforepush.

2026-11-26 build4639077 and branch verification: working checkout opalx-tps is on
692-add-tps-based-map-tracking-and-analysis-linear-migration-nonlinear-maps-and-split-operator-space-charge.
Local HEAD, live remote branch and PR693 head all equal
630f881766d8a50b99d801daebddeaba9c9ffc35; PR base is master; working tree clean.
CDash4639077 is PR-693 OpenMP Release4-rank, raw paths confirm build-630f8817,
173 tests pass, zero build/configure errors. Its50 captured warning records are
30 Enge-inl.icc +18 AsymmetricEnge.h (workspace maybe-uninitialized diagnostics
and notes) +2 TestLossDataSink dangling-else warnings. Same warning families
already occur in saved master baseline4636171; counts are capped and include
notes/repeated template instantiations. No captured TPS/iterator/SpaceCharge
signedness diagnostics in this build. No source edits. Full raw response saved
as prs/693/cdash-warnings/build-4639077.json. User asked branch correctness while
investigation was active; verification complete, warning explanation ready.

Active housekeeping task2026-11-26: user asksfixremainingwarnings. Startingclean
630f88176. ScopeEngeworkspace maybe-uninitialized andknownGoogleTestdanglingelse;
removeobsoleteFFT2D5testcomparisonbranches/unusedhelperpreviouslyidentified.
InvestigationfoundrealEngeboundsissue: maxderivative12 inclusiveconfigtables13,
workspacearrays12, getEnge/setupWorkspacefill0..n. Somehostentrypointsvalidate
negativeorderbutothersdon't. Planconsistent13-entryworkspace,checkedhostorder/output
validationbeforeallocation/launch,devicepreconditionguard,highestorderandinvalid
requestregressions; preservemath/tolerances. Correctinclusivefinalisecleanup too.
Bracesonlyforconditionaltestassertions;keepnativeFFT2D5expectationswhenremoving
obsoleteundefinedmacrobranches. VerifyGCC13warning-as-errors,focusedsingle/MPI and
fullsuite. No warning suppressions or externaldependencychanges. No commit/push
requested for this task.

Housekeeping progress: Enge Workspace capacity13 foradvertised0..12; hostrequests
validateorderbeforeallocation/n+1andoutputshapes; setupWorkspaceabortsguardsinvalid
deviceorders, soallreadprefixentriesdefinitelywrittenwithoutblanketzero-init.
EngeConfigmaxboundaliasesworkspace; releaseclearsall13cachetableentries.
Added3regressions(total) covermax12constantoracles,workspacecanary,rawpointer/scalar/
batchpaths,negative/13/INT_MAX andshaperejectionwithunchangedoutputs; staticcapacity
assertion. Existingmath/tolerancesunchanged. Focused2/2pass. Fullbuild/testsession
84659active;initialfullbuildfailedbecausecapacityassertwasbeforeincludes,fixed.
GCC13.5ARM64 before/afterchecks8/8compile:4baselineTUswarn,4patchedTUspasswith
-Werror=maybe-uninitialized; evidence gcc13-results.json inhousekeepingdir.
Dockerdoesnotshare/opt directly;copiedMPIheaders to/tmp/opalx-housekeeping-mpi-include
formount;checkscompile-onlyusingbaselinegeneratedheaders,fullruntimeClang/OpenMP.
Braced9conditionalGTestassertionsinfivefiles. Removed17obsoleteFFT2D5conditional
groups,unusedPhiValue/expectPotential; nativeexpectationskept. Strictdangling-else/
unused-functionsyntaxchecksactive. No sourcecommits/push requested.


Housekeeping completed locally (2026-11-26): 11 source/test files changed on the existing
PR #693 branch at base 630f88176. Enge workspace now holds orders 0..12 inclusively;
host order/shape checks precede allocation/launch, device setup guards invalid orders,
and cleanup clears all 13 table slots. Doxygen updated and three regression cases
added. Nine conditional GTest assertions braced; obsolete FFT2D5 backend branches
and unused potential helper removed while retaining all active native expectations.

Validation complete: full Clang Release/OpenMP build succeeded, 173/173 CTest tests
passed, including existing two-rank LossDataSink and CyclotronProbe tests. GCC13.5
Linux ARM64 checks reproduce baseline warnings in four TUs and pass all four patched
TUs with -Werror=maybe-uninitialized. Five test TUs pass strict dangling-else and
unused-function checks. All 11 files pass root clang-format; diff check and final
review pass. No numerical tolerance changes or warning suppressions. GPU validation
of this patch remains for CI. No commit/push requested or performed for housekeeping.
Report and durable logs: cdash-warnings/housekeeping/housekeeping.md, full-build.log,
full-tests.log, gcc13-results.json, strict-warning-results.json. Next step: user review
and, if requested, commit/push for GPU CI. No remaining local test failures.

2026-11-26: User explicitly authorized commit and push. Housekeeping committed as
e5f18a4923c8dc1eedcec791dd504822816e9b54 (Fix Enge derivative bounds and clean up test warnings)
and pushed to the existing PR #693 feature branch. Remote and PR head verified;
working tree clean. Prior validation: all 173 tests and strict compiler checks pass.
CUDA/HIP validation remains for CI. No other repositories published.

2026-11-26: Investigating MI300 failures after e5f18a492. GitHub status confirms OpenMP/GH200 success and MI300 failure. CDash latest MI300 Release one/four ranks: 172 pass, one failure; Debug: 171 pass, two failures. Release4 failed executable is TestEnge. Fetching GraphQL test output and warnings; no source changes yet. CDash GraphQL endpoint is /graphql (not /api/graphql); tests expose output/command fields.

MI300 diagnosis complete (no source edits): e5f18a492 builds confirmed. Release1/4 fail only
new TestEnge pointer/batch equality: difference 1.11e-16 =8ULP, exceeds GTest4ULP; both
satisfy existing1e-14 constant oracle. Debug Enge/AsymmetricEnge timeout300s in new
order12 cases. Expanded q12 has140152 rows/77 distinct power vectors; repeated calls
are expensive, but no HIP profiling done. Captured MI warnings:46 TrackReferenceStep
HostPolicy parameter records +1 upstream Getrf unusedA0 +3 instantiation notes, capped50.
Recommended tolerance alignment for nonzero cross-path value and dedicated review of
q-table compaction/performance without increasing timeout; numerical summation changes
need validation. Full diagnosis/query/raw JSON/count script saved under
cdash-warnings/after-e5f18a492. No source change, commit or push authorized/performed
in this investigation; next step discuss/implement targeted corrections.

Active Enge compaction task (2026-11-26), explicitly authorized: fix cross-path
comparison tolerance, compact derivative tables, add numerical equivalence tests,
retain300s timeout, run full unit suite then commit (push not requested). Starting
clean e5f18a492. Found compact q12 max coefficient5388768000 exceeds int32, so widen
q coefficients/storage/getQIndex to int64; H tables already compact and fit int32.
Plan exact coefficient/partition tests for q/h0..12 plus frozen expanded-table and
independent long-double reciprocal/Taylor derivative references, backend batch
checks incl nonlinear polynomials. Keep physical formulas and timeout unchanged.

Enge compaction implemented: q tables combine equal exponent vectors after each
order using int64 coefficients and g views. Order12 actual77rows, max5388768000;
h tables remain existing compact int32. Documented exact formula/type/summation
change. Constantcrosspath nonzero check1e-14; zero derivatives/canary still exact.
Added3cases total: exactq/hcoeff/partition counts0..12 anddevice64transfer, symmetric
expandedlegacy+independentproductrule+devicechecks on3 polynomials/5points/13orders,
asymmetric nonlinear independentchecks on5points/13orders. Newtest helper holds
expandedoraclehostonly; compensatedsumhandles ARM longdouble==double. Initial
focusedfailurewas naive expandedoracle accumulation error atn12, correctedoracle
without looseningbound; latestfocused2/2pass. Fullbuild/test session in progress,
logs /tmp/opalx-enge-compaction-full-*.log. Timeout/CMake unchanged. No commit yet.

Enge compaction validation COMPLETE before commit: full build clean, all173/173
CTest pass in67.62s, existingMPI tests included. Focused2/2pass0.45/0.17s; three
newGTestcases(9+4totalcases). FourTUs strictClangpass; focusedEngeDoxygen0warnings;
format/diff checks pass andfinaldiffreviewed. CTestJSON verifies bothTIMEOUT300.
Sixintendedfiles inclnewtestreferenceheader; report/logs preserved under
cdash-warnings/after-e5f18a492/compaction. Userauthorizedcommit; committingnext.
No pushrequested; actualHIP/CUDA/MI300Debug validationstillrequiresCI.

Enge compaction task COMPLETE, committed locally as 95879c44b4198f02e9d6222b1f1044e4a22e25ec.
Working tree clean; existingPR693branchahead1. All173testspassedbeforecommit.
No pushrequested/performed. Nextstepuser-authorizedpushforMI300CIvalidation.

2026-11-26: User explicitly requested push. Pushed Enge compaction commit
95879c44b4198f02e9d6222b1f1044e4a22e25ec to existing PR #693 branch.
Push succeeded; working tree clean. Full173tests passed before commit.
GPU/MI300 execution remains for CI; no new run outcome claimed.

2026-11-26 TRAVELINGWAVE visualization cross-check COMPLETE. User supplied
/Users/adelmann/Desktop/xbox/data. ActualgeneratednumVertices[0,0], trianglesempty,
color[7,0], compressedvertexbytes0; VTKPOINTS/CELLS0. InputCLICGpositiveL,noAPERTURE.
MeshGenerator recognizesTW/color/legend but skipsbodyforunboundeddefault1e6aperture.
SamegenericRFpath affectsRFCAVITY. Recommended display-onlyboundedfallbackwith
regressions, preservingphysicsaperture; notimplemented/requestedthisturn. No source
orDesktopedits. Evidence/reportprs/693/visualisation/travelingwave-crosscheck.md
andxbox-mesh-audit.json. ExistingTPSbranchcleanat95879c44b,pushed.

2026-11-26: User requested aperture in xbox input and explicitly chose50mm radius.
Edited /Users/adelmann/Desktop/xbox/single_particle.in CLICG definition to add
APERTURE="CIRCLE(0.1)" (parser uses full diameter in metres, halves internally).
Single targeted replacement verified; Desktop write via authorized escalation.
No simulation rerun or generated output modification; user must rerun to regenerate
mesh data. No repository code changes/commit/push.

Active Xbox visualization follow-up2026-11-26: after user reran with50mm aperture,
actualoutputstillnumVertices[0,0], CLICGentry=endposition ->zero nominal length.
Initialaperturediagnosisincomplete. SourceTravelingWaveRep copyctor omitsgeometry,
unlikeRFCavityRep; clone loses positiveconfiguredL. Actualrunstatrevision276d460c0,
olderthanlocal95879c44b,butdefectalsoexistscurrent. Planregresscopy/cloneandmesh,
reproducefailbeforefix, copygeometryinctor, fulltestsandscratchrunuserinputtoverify
nonemptygeneratedpython/VTK. Desktopinputsunchangedapartfromauthorizedaperture.
Scratchinputs/tmp/opalx-xbox-visualisation-check, reportprs/693/visualisation.
No commit/pushauthorizedforthisfollow-up.

Xbox visualization follow-up COMPLETE locally. Initialaperturediagnosisincomplete:
TravelingWaveRep copyctoralsoerasedGeometry. Added2regressionsandobservedbothfail
beforefix; fixedcopyctorgeometry(right.geometry), documentedcopyguarantee. Four
source/testfilesmodified,no commit/push. Full173/173tests pass67.92s inclMPI;
format/diffpass/buildno warnings. Userinputscratchrunbefore/afterempty->1152points
and1152trianglesgreenTW, stats103rowsidenticalenergy9.971223558026091MeV. MPI2run
passeswithsamegeometry/numerics, usesexistingCTestreuse--oversubscribe--bind-to none.
Desktop .py +data/root .vtk refreshedviapermittedescalation, backupsin
visualisation/clone-fix/desktop-before-refresh; originalinput/physicsoutputsunchanged.
VTKread/colorassertionspass; offscreenGUIrenderabortedinenvironment, notclaimed.
IMPORTANT correction: localbinaryalsoprintsrevision276cached, so previousrevision
stringdoesnotproveuserbinaryold; don'tinfersourcefromit. Actualsource958+localfix.
Evidence/reportlogsvisualisation/clone-fix. FutureOPALXrunsneedcorrectedbinaryor
willoverwritemeshwithemptydata; sourcechangesreadyforreview/commitifrequested.

Active TW displayshape task2026-11-26: user requestsattachedroundedcellphotoand
NUMCELLS-awarevisualization. Preservepending4fileclonefixon95879c44b. Planread-only
getNumCells, continuousroundedN-cellmeshwithneck/endflanges/bore, nominalextent
unchanged. Schematicdisplayradiuscappedbyfiniteapertureandcellpitchtoavoid26thin
washerswith50mmtrackingradiusinXbox. ExactlyNbulges plus2endbeam-pipe sections,
cellpitch=L/(N+2);noRF/acceptancechanges. Addcellcounts1/2/9/26, topology/bounds/
invalidinputregressions. Fulltests +Xbox1/2rank equivalence, regenerateDesktop
visualisationfiles. AllMDinprs693. No commit/pushrequested.

TWcellshapeimplementedandfocused2/2tests pass. Newread-onlygetNumCells getter;
getTravelingWave buildscontinuousclosedhollow lathe,Nroundedbulgeswithneck/end
flanges,pitchL/(N+2),radii<=suppliedapertureand0.8pitch. Bothrectangular/elliptical
aperturesuseTWshape. Guardinvalidcounts/dimensions/unsignedindexrange. Tests
countbulgesgeometricallyfor1/2/9/26cells, twoaspect/radiiscales, manifoldopposite
edgepairs,positivevolume,nozeroareafaces,bounds/typeandphysicspropertiesunchanged.
Existingclonefixpreservedandcount26cloneverified. Fullbuild/testsactive logs
/tmp/opalx-tw-cells-full-*.log; thenXboxregeneration1/2rank andpreview. No commit/push.

TWdisplaycellshape task COMPLETE locally. RoundedcontinuousN-cellbodywithneck/
endflanges/bore,exactNUMCELLS viaread-onlygetter,displayradiuscap0.8pitchandfinite
aperture,nominalextent/physicsunchanged. Eightmodifiedfilesinclpendingclonefix;
no commit/pushrequested/performed. Focusedpass; initialfullrun172/173failedonly
existingTestSolenoidold1152vertexsnapshot,updatedto2/26cellserializedcounts;
FINALall173/173pass10.38s. Buildnowarnings,Doxygen0warnings,format/diffreviewpass.
ActualXbox1/2rankruns26bulges15372vertices30744triangles; all103statrowsidentical
topreviousshapeandbetweenranks,energy9.971223558026091MeV. Desktop .py+data/root
.vtkrefreshedwithbackupsunder visualisation/tw-cells/desktop-before-cell-shape.
PreviewactualmeshorthographicMatplotlibprojection xbox-26-cells.png inspected;
notinteractiveVTKrendering. Report,verificationJSON,script/logs/snapshotsunder
prs/693/visualisation/tw-cells. Userinput/physicaloutputsunchanged. Future runs
needupdatedlocalbuildtoavoidoldshape. Nextstepuserreview/commitifrequested.

2026-11-26: User explicitly authorized commit and push. Combined traveling-wave
geometry-copy fix and NUMCELLS-based display committed as a813732ef4f994631cced384fd8ddade790601ca
(Preserve traveling-wave geometry and render configured cells) and pushed to
existing PR #693 branch. PR head verified at this revision; working tree clean.
All 173 tests passed before commit; one/two-rank Xbox numerical checks unchanged.

ActiveAMDwarninganalysis2026-11-26(userrequestsanalysisonly): currenthead
a813732ef. GHstatusOpenMP/MI300/GH200allsuccess. Latest9PRbuildsall173tests
pass; MI3003configurationscapture50warningrecords,OpenMP/CUDA0buildwarnings.
FetchingrawMI300diagnostics4639632/4639666/4639669viaGraphQL; compareprevious
e5f18a49warningsandclassifyunusedparametersvsvariablesandnotes. No sourcechanges.
Evidencepathprs693/cdash-warnings/after-a813732ef.

AMDunusedwarninganalysis COMPLETE, no source changes. Correcta813732ef verified
fromGHstatusandbuildpaths. All3MI300configs0errors/173pass; sameforOpenMP/CUDA
with0buildwarnings. EachMI50capturedrecords=46HostPolicyunusedparameterwarnings
(20distinctparameterlocations,repeatedTUs)+1upstreamGetrfA0unusedvariable+3notes.
Capturecap50limitscompleteness. NormalizedReleasewarningsidenticaltoe5baseline.
CauseHostPolicycallbackargsusedonlyKOKKOS_IF_ON_HOST, erasedHIPdevicepass; device
bodyabortsguardsstdfunction. Proposelocal[[maybe_unused]]intentannotations, retain
callbacks/guard/interfaces. A0trulyunusedinKokkosDeviceGetrf, upstreamorrevieweddep
patch; no _depsedit, solverchangeorblanketwarningflag. Deviceinstantiationdoesn't
implyTPSHostSpaceLUexecutesonGPU. ExistingRFEventStep/TrackReferenceSteptests
relevantforfuturecleanup. Rawjson/query/inventory/reportunder
cdash-warnings/after-a813732ef. No new testsneededforanalysis; workingtreeclean.

ActiveAMDcleanup2026-11-26: userauthorizedfixes, thenaskedlocation; confirmed
/Users/adelmann/git/opalx-tps PR693branch. Startingcleana813732ef. Addednarrow
[[maybe_unused]]HostPolicyparameterannotations documentingHIPdevicepass; guards
andcallbacksunchanged. PlantrackedCMakeGetrfworkaroundforfetchedknown5.2header
withSHA256gate, removesonlyunuseddeviceA0declaration, idempotent; installed/unknown
versionsuntouched. ApplyafterKokkosKernelstargetavailableinclIPPLprovided. Isolate
localsharedsourceoverrideintobuild-privatecopybeforeconfiguring; preserveIPPL
sharedcache. Addconfigurefixturechecks/pristine+alreadyfixed+unknown+installed,
strictdevicebranchcompileandfullunit/HIPwarningreproductionifavailable. No commit
orpushrequestedforthiscleanup.

AMDcleanupimplementationcomplete/testsinprogress:3intendedfiles TrackReferenceStep.h,
TPSDependencies.cmake,newKokkosKernelsWorkarounds.cmake. GuardedtrackedCMakecleanup
appliesonlyexact5.2.0headerSHA/pristine->knownpatchedSHA, removeonlydeviceA0,
idempotent/unknownsource/installedtargetskip. InvokedforbothTPS-fetchedandIPPL-
providedfetchedtarget. ConfiguredexistingbuildwithprivateKernelscopyin
build_openmp/_deps/kokkoskernels-opalx-src, sharedIPPLheaderSHAunchanged.
SevenCMakefixturechecksPASS inclidempotencemtime,unknown/no/empty/installed/IPPL-
providedcases. ClangactualHostPolicywithdeviceguardbranches:baseline20unused
parametererrors,patched0. ActualGetrfDeviceimplementationforcedinstantiation: 
baselineA0unusederror,patchedpasses-Werror=unused-variable. ThesearehostClang
compilationchecks,notactualHIPexecution. Fullrebuildsession17199activeat95%;
logs/tmp/opalx-amd-cleanup-{configure,build,tests}.log. No commit/push.
Reproductions/scripts/resultsinprs693/cdash-warnings/amd-cleanup.

AMDcleanup COMPLETE locally,3intendedfilesunchangedfromreview. FullRelease/OpenMP
rebuildnowarnings/errors; all173/173CTestpass72.37s inclRFEventStepMPIandhost
reference/TPS/MPItests. StrictClangreproductionsbaseline20HostPolicyerrors+GetrfA0
error,patchedbothpass. SevenCMakefixturechecksPASS. SharedIPPLheaderstillpristine;
onlyprivatebuilddependencycopycleanedup. Format/diffchecks/finalreviewpass.
ActualHIP/CUDAstillneedsCIafteruser-authorizedpublication. No commit/pushrequested
orperformed. Evidence/report/scripts/logs inprs693/cdash-warnings/amd-cleanup.
Localbuildcacheoverride nowpointsbuild_openmp/_deps/kokkoskernels-opalx-src; cache
before saved. Unknown/installedheadersleftunchanged;sourceworkaroundonlyknown5.2.

2026-11-26: User authorized commit and push. AMD cleanup committed as
ca7f4c45d43fce2172e7eff6861d7ccf046875e9 (Fix unused diagnostics in RF host adapters and Kokkos Getrf)
and pushed to existing PR #693 branch. PR head verified at this revision;
working tree clean. All173unit tests passed before commit; compiler/fixture
checks passed. Actual HIP/CUDA validation remains for CI.

2026-11-26 branch inclusion check: remote codex/pr693-host-enge head
6292012cbc90ae1d8a191d55606e347a710df4a3 is an ancestor of current PR693 head
f8ac635389152f906f0df022978e6a834e671ba0 (merge parents6292012 +ca7f4c45d).
Therefore fully included in PR branch. PR693 remains OPEN, not merged into master.
Read-only fetch/check only; localcheckout not pulled or switched.

ActivePR693sync/rebuild task2026-11-26: userrequestedupdatelatestbranchandfulltests.
FetchedverifiedPRheadf8ac635389152f906f0df022978e6a834e671ba0. Checkoutalreadyat
thatheadandclean(startofthisturn,possiblyupdatedelsewhere); pullingff-onlytoverify.
Reuseexistingbuild_openmp Release/Clang21/privatepatchedKokkosKernelssourceoverride;
configurethenfullbuildandallCTestexistinglaunchers. HostEnge scalaroptimization
fb4599614includedvia629/f8merges. No sourceeditsorpushrequested.
Logs/tmp/opalx-pr693-f8ac63538-*.log;finalevidenceprs693/validation/f8ac63538.

PR693sync/rebuild task COMPLETE2026-11-26. Checkoutalreadyatlatestf8ac635389152f906f0df022978e6a834e671ba0;
fetch+pull--ff-onlyconfirmedup-to-date. Configure/buildexistingReleaseOpenMP/Clang21
succeededwith0warning/errorrecords. All173/173CTestpass65.62s incl35TPSandMPI.
PRheadrecheckedaftertestsstillf8ac63538; workingtreeclean. No sourceedits/commit/
pushperformed. Logs/reportprs693/validation/f8ac63538. LocalOpenMPvalidationonly.

2026-11-26 user requested clang and commit/push. Ran CI-identical clang-format21.1.8
on96PRsourcefiles againstorigin/master. OnlyEnge.h failed(two aliasalignmentspaces).
Appliedformat; all96pass; diff-wempty/diffcheckpass. Priorfull173tests passedonf8
andunchangedtokensjustify no rerun forspacingonly. Committing/pushingexistingPR693.
Evidencevalidation/clang-format-f8ac63538.

Clang-format task COMPLETE: committed/pushed fa1671564e8eba180610d8aba6fb320105ad38ea (Format Enge host configuration aliases).
PR693headverified,workingtreeclean. All96PRsourcefilespassclang-format21.1.8.
Onlywhitespacechanges; prior173unit/MPItests passed atparentf8ac63538.

ActiveMATCHstageplanning2026-11-26: userasksworkin~/git/opalx-match,pull/fetchand
checkout694-add-named-match-command-part1, mergePR693and698,thendiscussfirststage.
Issue694readfull:single-bunchRINGstablezero-current4Dcanonicalmatching;namedCOF/
MATCHresults,existingMultiVariateGauss/LAPACK/TPS,explicitlongitudinalinputsand
initialrestrictions. PR693headfa1671564open;PR698headb444cccc697-cof-housekeeping
open. ~/git/opalx-matchcurrentlynotGit; inspectingdirectorybeforeinitializing
requestedcheckout. No implementationbeyondmergesuntilstageagreed; no pushauthorized.
AllMDremainprs693peruserpersistedpreference.

MATCHpreparation/first-stagediscussion COMPLETE2026-11-26. Emptyopalx-matchcloned
requested694branch,pullconfirmedcurrentbase0c85. MergedPR693fa1671564->d4953fade
andPR698b444cccc->e433c56ee. OneCofCmdcppconflictresolvedpreservingTPSanalysis
andnewCOFreport/JSONbehavior. Bothdependencyheadsverifiedancestors;treeclean,
31commitsaheadofremoteincludingdependencyhistory. No pushrequested/performed.
Clangsyntax3mergedcpppass usingnewsource+existingtpsgenerated/dependencyincludes;
no fullnewcheckoutbuildorunittestsrunyet. No MATCHfeaturecodeimplemented.
Proposedstage1command-onlynamed4Dcovariance/typedCOFsnapshot, canonical/formproof
first, explicitnormalizedrmsmodeemittanceunits/order, stableSPDmath/stdout/JSON/
tests; distributionpipelineintegrationstage2withissue694restrictions.
Detailedplan/evidenceprs693/match-694/first-stage.md andmerge-syntax-results.json.
Nextdiscuss/agreestagecontractthenestablishnewbuildbaselinebeforeimplementation.

## MATCH stage1 local completion — 2026-11-26

Working checkout ~/git/opalx-match, branch694-add-named-match-command-part1, prerequisite merges local at e433c56ee57b6da484687ab61bbb96bd1627501b; no feature commit/push yet. Four approved steps implemented: typed COF optics snapshot/canonical magnetic tangent conversion/matched4D covariance/named MATCH+JSON/report.177/177 corrected C++-only unit tests pass, focused one/two-rank tests pass, Doxygen empty warnings, manual validates/renders. User corrected unit test scope: no OPAL .in files or lattice-input execution in unit_tests; removed draft fixture/parser workflows. Standalone integration input/script/results moved at explicit user request to ~/git/dba-lattice/dba-match-1. DBA original source unchanged; FFA suggestion superseded by "cont with DBA". Detailed state and evidence in prs/693/match-694/first-stage.md. Build uses new private IPPL master78651d0 because inherited3.5.0 lacks merged OPALX P3M interface. Fine-FD hard-edge noise is documented and strict band unchanged. Distribution generation is the next, separately scoped stage; not yet implemented.
