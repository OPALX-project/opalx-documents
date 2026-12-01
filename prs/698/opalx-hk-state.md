# COF housekeeping and versioned export — issue 697

## Current status
Completed current user requests: committed housekeeping, implemented and committed schema/manual, removed the newly introduced COF integration checks at the user's explicit direction. Nothing pushed.
OPALX checkout: /Users/adelmann/git/opalx-hk, branch697-cof-housekeeping, clean working tree, ahead3.
- 95e38e0f3: atomic overwrite and console housekeeping.
- 75c531821: versioned beam-specific orbit JSON (included Python->CMake driver replacement at that point).
- b444cccc6: removed COF integration checks, fixture and CTest registrations as requested. No Python test files remain, and no CheckCofHousekeeping script/fixture remains in the current tree.
Manual checkout: /Users/adelmann/git/opalx-manual, existing branchcodex/ffa26-scaling-notebook.
- 1953deb: housekeeping documentation.
- d82144b: schema/migration/filename documentation and validator contract.
Manual has ONLY unrelated pre-existing HANDOFF.md, REMEMBER.md and untracked feature-review edits; preserve them.

## Implemented behavior
- Existing COF OUTPUT replaced atomically via unique sibling temporary file after successful solve and checked write/close; failures preserve existing result. Rank-zero writes; collective failure/launch state retained. Omitted OUTPUT means no file.
- INFORM4 matrix/stability/tunes; INFORM5 solver details and lambda[]. Labelled aligned One-turn-matrix, Near-integer status on COF heading, full tunes on aligned nur/nuy lines; removed requested boilerplate. SDDS creation/append announcements and OT work summary at5.
- JSON schemaopalx.closed_orbits, version1. Species definitions separate from orbits; each COF exports its one solved beam with IDorbit_<lowercase beam> (BEAM1->orbit_beam1), beam_id/cof_id/line_id. Grouped reference, section/units, solution/launch, solver/settings/counts, optics/eigenvalues/full-tune availability, return diagnostics. Pretty output, full precision, correct JSON escaping, finite-value checks.
- Filename is ALWAYS user-selected OUTPUT. closed_orbits.json and closed_orbit_beam1.json are conventions only, no automatic filename/default.
- No multi-bunch TRACK implementation, no fabricated bunch/species placeholders in real exports, no implicit collection append. JSON import/restart not implemented. Future collections must resolve unique orbit/species IDs; repeated solves for same beam retain its beam-derived ID.
- No solver/pusher/numerical tolerance changes.

## Validation
- OpenMP build passed for executable and existing numerical tests.
- Four existing C++ numerical tests passed; all remain registered: TestOneTurnMap, TestClosedOrbitInitialState, TestClosedOrbitSolver, TestLinearMapEigenAnalysis.
- Before user requested removal, the command regressions passed on1/2 ranks for schema, actual proton/electron solves, unavailable full tunes, overwrite/error preservation, logging3/4/5 and INITIALORBIT. These checks are now REMOVED; do not recreate them without user instruction.
- After removal, CMake reconfigured successfully; CTest inventory confirms zero TestCofHousekeeping tests and all four C++ numerical tests retained. Diff reviewed and whitespace checked before committing removal.
- Isolated legacy/v1 comparison: all24 old JSON values exactly preserved for fixture AND actual school case. School export identical on1/2 ranks.
- Manual validator passed58 chapters; both modified pages rendered. C++ formatting/diff checks passed. Validator checks new schema paths and legacy migration is documented.

## School compatibility (local, outside Git)
/Users/adelmann/git/FFA-School-26/opalx/school-6-cell verified not a Git repository (including parents).
Added orbit_result.py adapter legacy/v1 -> historical analysis view, explicit beam selection, ambiguity/version rejection. Updated plot_mura.py, mura_literature_check.py, reconstruct_mura.py, validate_mura.py; validation uses JSON return diagnostics or archived console fallback. Python source changes here are local, not part of OPALX/manual commits. These are analysis scripts, not unit tests.
Reader compilation and legacy/v1 compatibility/error tests passed; plotting and literature scripts succeeded on isolated v1 data. Actual school JSON values unchanged.
During work, user/another process removed all JSON files in live school directory, including original orbit.json, draft stub and new example. We did not delete/restore them. Do not assume those paths exist or recreate them without direction.

## Saved artifacts / logs
Actual new school JSON: /tmp/opalx-hk-schema-verification/school-rank1/orbit.json; rank2 sibling identical.
Actual fixture JSON: /tmp/opalx-hk-schema-verification/fixture/orbit.json.
Legacy fixture: /tmp/opalx-hk-format-discussion/orbit.json.
School plots/results: /tmp/opalx-hk-schema-school-consumers.
Logs: /tmp/opalx-hk-schema-{build,final-ctest,verification,manual-check,formats-render,tracking-render,school-plot,school-literature}.log; /tmp/opalx-hk-cmake-tests.log (before removal); /tmp/opalx-hk-remove-checks-configure.log; /tmp/opalx-hk-final-{manual-check,formats-render,tracking-render}.log.
Local toolchain: build_openmp/CMakeCache.txt, LLVM21/Homebrew libomp/macOS26.2SDK, MPIpreflags--oversubscribe;--bind-to;none. IPPLmaster78651d0 fetched normally; other dependency sources reused without edits. Earlier SDK/IPPL3.4/MPI-slot failures were resolved.

Next: user review or further requested changes. Push requires explicit authorization.

## Published at user's explicit request
Pushed branch697-cof-housekeeping to origin successfully (HEADb444cccc6). Created PR#698 targetingmaster: https://github.com/OPALX-project/OPALX/pull/698 . PRbody includes Fixes#697, final behavior, JSON migration and recorded validation. Verified open/non-draft, correct head/base and closing issue697. OPALX worktree clean and upstream synchronized. Manual branch and school sources were not pushed; companion documentation/readers are explicitly described as separate in PR. No attach_artifact tool is available in this session.

2026-11-26: read-only CDash warning investigation completed. Findings saved /Users/adelmann/git/opalx-hk-cdash-warning-review.md. Displayed builds are PR693/9c134924d with173 passing tests; PR698 CSCS builds pending at check. Main concern: real potential uninitialized Enge scratch access for zero-exponent derivative-table column at order0; other groups include TPS iterator overflow diagnostic, device-unused host callback args, Kokkos Kernels complex host/device constexpr diagnostics, two test warnings and deprecated IPPL CMP0155 OLD configure policy. No source modifications.

## PR698 review discussion — 2026-11-27 (read-only)
User asks to check review comments and discuss replies/fixes, not implement/post yet. Current checkout/head clean atb444cccc6.
Reviewer MichZampetakis has3 valid findings:
- input-deck collision (P2): OUTPUT=./case.in replaces active deck. Use OpalData::getInputFn plus canonical/equivalent checks (including relative/symlink/hard-link aliases) before solve/write. Consider CALL decks explicitly: parser inputStack is private, top-level input getter alone does not cover included active decks.
- mode regression (P2): mkstemp0600 mode survivesrename; newfiles ignoreexpected0666&umask, existing0664 losesgroup access. Preserve existing ordinary mode before rename; for newfiles use exclusive creation with0666 so kernel appliesumask. Avoid globally togglingumask just to inspect it (OpenMP processglobal side effect). Short random sibling candidate + open(O_CREAT|O_EXCL) can solve mode+longbasename together; handle EEXIST retries, fchmod errors and cleanup.
- longbasename (P3): output+'.tmp.XXXXXX' exceedsNAME_MAX. Short independent sibling basename in target parent keeps atomicrename.
Independently reproduced on local built executable using isolated task-created copies: inputcollision exited0 and deckreplaced; existing0664->0600; newfile underumask022->0600; valid255-byte basename failed with name-too-long diagnostic. Logs /tmp/pr698-review-{input-collision,shared-mode,new-mode,long-name}.log. No source edits, PR replies, commits or pushes.
Review links: https://github.com/OPALX-project/OPALX/pull/698#discussion_r4706138270 ; #discussion_r4706038960 ; #discussion_r4706064250 . Proposed response should acceptall3, retain atomicreplacement/rankzeroerrorpropagation, describe concrete checks after fixes without claiming implemented. Validate via isolated1/2rank runs, preserving user's instruction not to add the removed integration testdrivers.

## PR review fixes authorized — 2026-11-27 (in progress)
User requested implementing all3 findings and checking1/2 ranks. Changes are intentionally uncommitted/unpushed pending review.
- CofCmd.cpp: early output guard and pre-publication recheck against main deck and active disk input stack; weakly_canonical plus equivalent covers spelling/symlink/hard-link aliases.
- OpalParser.{h,cpp}: read-only getActiveInputFiles accessor, filtering disk streams including CALL parents, excluding memory streams.
- Cof writer: short random .cof-XXXXXXXX sibling names, open(O_CREAT|O_EXCL,0666) applies kernel umask, retriesEEXIST only. Captures creation mode, writes privately0600, flushes, restores existing ordinary permissions or umask-derived creation mode, checked close/rename. RAII owns fd/temp on all failures, does not remove published path.
- Fresh incremental build in progress (session21101), log /tmp/pr698-review-fixes-build.log. Need isolated manual reproduction script and1/2-rank matrix; no committed integration drivers per user preference. Update manual file-formats only (tracking/commands currently have unrelated pre-existing edits).

Build passed. First manual run caught libc++ equivalent() returning operation_not_supported for missing destination; updated guard to check existence before identity comparison, retaining canonical path checks. Rebuilding session47456. Isolated reproduction matrix script /tmp/pr698-verify-review-fixes-v2.py (not a repository test); output /tmp/pr698-review-fixes-20261127-v2. Matrix covers4umasks, existingmodepreservation,255bytebasename, direct/relative/absolute/dotdot/symlink/hardlink/parentdir/entry aliases, CALLchild/parent/alias, missingparent/rename/solve errors and tempcleanup on1/2ranks. Manual file-format paragraph updated with activeinput guard and mode semantics.

Review fixes: OpenMP build passed and42 primary isolated cases passed (21 each on1/2 ranks), includingall3 review reproductions, input aliases/CALL parents,4umasks, existingmodes, write/rename/solverfailure preservation and tempcleanup. SuccessfulJSON exactly matches pre-fix reference. Additional nesteddirectory/readonlyold-inode cases underway; existing5 C++ parser/numerics tests built and now running. File-format manual validator58chapters and HTML render passed. No repository testdriver added, no commits/pushes/replies.

## PR review fixes complete — uncommitted, 2026-11-27
All3 fixes implemented and reviewed. Source files changed: src/Track/CofCmd.cpp, src/OpalParser/OpalParser.{h,cpp}. Manual change: /Users/adelmann/git/opalx-manual/reference/file-formats.qmd only; unrelated tracking/commands/HANDOFF/REMEMBER edits preserved.
Validation completed:
- OpenMP executable and5 existing C++ test targets built with no new warnings/errors in task build logs.
- 42 primary isolated runs passed (21 cases each on1/2 ranks), plus6 additional nestedrelative/absolute output and readonlyexistingmode/old-inode cases (3 each on1/2 ranks):48 total. Source decks/symlink/hardlink aliases/CALLparents intact; expectedmode0644/0664/0600/0640 for umasks022/002/077/027; existing0664and0640 preserved irrespectiveumask; valid255byte output basename works; missingparent/rename/solve failures preserve existing data/modes and cleanup; pre-existing temp-name sentinel not deleted. Extra0444existing file preserved original inode/content via hardlink while new export retained0444. All successful JSON exports exactly matched pre-fix numerical/schema baseline.
- Existing CTest5/5 passed: TestMacro, TestOneTurnMap, TestClosedOrbitInitialState, TestClosedOrbitSolver, TestLinearMapEigenAnalysis.
- Manual validator58chapters and affected page HTML render passed. clang-format and git diff --check pass. No numerical/API solver changes; parser gained documented read-only active disk input accessor.
- No testdriver added to repository, per user request. Isolated manual scripts/logs remain under /tmp.
Evidence: /tmp/pr698-review-fixes-20261127-v2/results.json and /tmp/pr698-review-fixes-extra-20261127/results.json; logs /tmp/pr698-review-fixes-{build,tests-build,validation-v2,validation-extra,ctest,manual,render}.log; reproducible scripts /tmp/pr698-verify-review-fixes-v2.py and /tmp/pr698-verify-review-fixes-extra.py.
Initial validation caught libc++ equivalent() on nonexistent path returningoperation_not_supported; guard now checks existence before identity comparisons. Rebuilt and full matrix passed. First failing isolated run retained /tmp/pr698-review-fixes-20261127 for traceability.
Scope: preserve ordinary rwx mode bits, not an ownership/ACL migration feature. Checks guard accidental aliases and recheck before rename; no claim of transactional protection against hostile concurrent filesystem mutations. Atomic replacement remains error/visibility safe without crash-durability fsync guarantee.
No commits, pushes or GitHub replies for these fixes. Next: user review/authorization to commit/push and/or post replies.

## Review fixes committed, pushed and replied — 2026-11-27
At user's explicit authorization, source fixes committed asab7efc065b5d3a18a268a1f72e20b4e8c6056866 and pushed to origin/697-cof-housekeeping. PR698 head verified at this commit; local OPALX working tree clean/upstream synchronized.
Posted and verified three inline replies, each citing commit and relevant1/2-rank validation:
- Permissions reply4714386201 to4706038960: https://github.com/OPALX-project/OPALX/pull/698#discussion_r4714386201
- Longname reply4714387267 to4706064250: https://github.com/OPALX-project/OPALX/pull/698#discussion_r4714387267
- Inputprotection reply4714388302 to4706138270: https://github.com/OPALX-project/OPALX/pull/698#discussion_r4714388302
Threads were replied to, not resolved. Companion manual paragraph committed locally asde507cc on existingmanualbranch; not pushed because publication request concerned OPALX PR698. Unrelated manual changes remain untouched. No further work pending for this request.

Manual push authorized and completed: pushed1953deb,d82144b,de507cc to origin/codex/ffa26-scaling-notebook in OPALX-project/opalx-manual. Confirmed local HEAD matches upstreamde507cc. Existing uncommitted manual changes preserved; no additional commit or PR created.

## New review6085061672 — 2026-11-27 (in progress)
User flagged two further findings on PR698; implementing them uncommitted/unpushed, with no replies yet:
- CALL files already parsed lost protection when removed from active parser stack. Added per-OpalData instance canonical input history, registered on successful FileStream open, used by COF guard. History resets with OpalData; removed now-unused active-stack accessor. Scope is disk input decks, including completed/nested CALLs, not arbitrary field/particle data files.
- Existing group could change on atomic replacement. Writer now fchown's temporary file to existing gid when different, before restoring mode bits. Failure throws before rename, preserving old file. Need validate project-group preservation and safe failure to set inaccessible group.
Incremental OpenMP build completed, log /tmp/pr698-review2-build.log. Need new1/2rank completed-CALL/group cases, priorcase regression with new input diagnostic, existing C++ tests, docsupdate/validation/render and diffreview. No new repository testdrivers (user explicitly removed prior ones).

New review fixes complete and reviewed, still uncommitted/unpushed:
- 26 new isolated cases passed (13 on each1/2ranks): completed CALL direct/dot/absolute/symlink/hardlink aliases; input read through symlink; completed nestedouter/inner; protection survives a later unrelated CALL; valid output after completedCALL; existing0640/0664 projectgid differentfromtempdirectorygid preserved; real non-membergid fchown denial fails safely preservingoldbytes/mode/gid and removingtemp.
- All48 earlier regressions passed with updated input diagnostic (42primary+6extras) on1/2ranks. Total74 cases. SuccessfulJSON/numerical results exactlymatchbaseline.
- ExistingCTest5/5passed (TestMacro, TestOneTurnMap, TestClosedOrbitInitialState, TestClosedOrbitSolver, TestLinearMapEigenAnalysis). OpenMP build and formatting/whitespace checks pass; manual validator58chapters and affectedpage render pass.
- Changes: OpalData.{h,cpp}, FileStream.cpp, CofCmd.cpp; removed now-unused OpalParser active-stack accessor from.{h,cpp}. Public API Doxygen documents run-history/reset semantics. Manual reference/file-formats.qmd updated for completedCALL andgroup-preservation/safefailure. No newrepo testdrivers, solver changes or tolerance changes.
Evidence /tmp/pr698-review2-{new-cases,regression-main,regression-extra}/results.json; logs /tmp/pr698-review2-{build,new-cases,regression-main,regression-extra,ctest,manual,render}.log. Reproscript /tmp/pr698-review2-new-cases.py. Group-denial setup uses taskowned /tmp/pr698-group-denial-fixture with non-membergid0, output dirsgid20 and temporarycreatedgid20; no privileged execution required. Existingprojectgroup12 differedfromtempgid20.
No source commits, pushes or review replies for this review yet. Next: user review/authorization to publish/respond.

## New review fixes published — 2026-11-27
User explicitly authorized committing/pushing both code and manual and replying to the2new inline comments. Completed:
- OPALX27dd6f42d55f3db57c7e499fc3e47cd97ae959d7 committed/pushed to origin/697-cof-housekeeping; PR698 head verified. OPALX worktree clean/upstream synchronized.
- Manuala06fa1e committed/pushed to origin/codex/ffa26-scaling-notebook; only reference/file-formats.qmd staged; unrelated manual edits preserved.
- Reply4718739590 to completed-CALL comment4716911348: https://github.com/OPALX-project/OPALX/pull/698#discussion_r4718739590
- Group-preservation reply posted to4716915151; verified via final comment-list query. Replies cite code27dd6f42d, manuala06fa1e and1/2-rank results. Threads not resolved (not requested). No pending work for this request.

## Master merge started — 2026-11-28
User requested merging master and showing conflicts. Fetched origin; merged origin/master64c8c5cc7 into current697-cof-housekeeping using --no-commit --no-ff. Merge intentionally left in progress for review; no resolution/commit/push.
Exactly one conflicted file/region: src/Track/CofCmd.cpp markers at646,678,684. Ours adds formatted level4 optics report and eigenvalue routing; master migrates LinearMapEigenAnalysis input from raw result.matrix to opalx::maps::toTpsClosedOrbitMap(result,c.section,c.tracking.momentum). Recommended resolution: retain master's TPS conversion/analyze call and retain our formatted optics/eigenvalue reporting, rather than reintroducing master's unfiltered writeReport(out,...). Other master changes auto-merged/staged, including OrbitThreader.cpp and TPS sources/tests. Tests not run with unresolved markers. Next: user's review/instruction to resolve merge.

## Master merge resolution authorized — 2026-11-28 (in progress)
User requested resolving conflict with master's TPS conversion and oursformat/loglevels, then build/check1/2ranks. Resolved CofCmd.cpp accordingly and staged file; gitls-files-u empty. Merge remains uncommitted/unpushed. Build running session24723, log /tmp/pr698-master-merge-build.log; newmaster includes Kokkos Kernels TPSdependency/adapter. Need validate TPSintegration and relevant existingC++tests, liveCOF1/2rank reporting/numericcomparison and filesystemfixes. No repositorytestdrivers toadd; use isolatedmanualscripts. Inspect any buildconfiguration drift, retain current dependencies/toolchain unlessneeded.

Merge resolution build passed, including new Kokkos Kernels dependency and TPSadapter/integration executables. All74 isolatedfilesystem regressions passed on1/2ranks (42base+6extra+26completedCALL/group); six info3/4/5+TRACKhandover cases passed on1/2ranks with exactly unchanged JSON. Existing/newrelevant8C++CTest running, log /tmp/pr698-master-merge-ctest.log. School1/2rank numericalcomparison in /tmp/pr698-master-merge-school. No conflictsremain; resolvedCofCmd staged. Merge still uncommitted/unpushed.

## Master merge resolution validated — 2026-11-28
Conflict resolved exactly as authorized: master's toTpsClosedOrbitMap+analyze(opticsMap,ev), our formatted optics report and INFORM4/5routing. Git index has no unmerged entries; staged CofCmd diff adds TPS header/conversion, retains all branch reporting and file-safety work. Merge origin/master64c8c5cc7 remains in progress, staged but NOT committed/pushed. Total incoming merge118files is master's PR693/TPS work; no unrelated manual edits made.
Validation complete:
- OpenMP build passed for executable, existing4numeric targets, TestTpsClosedOrbitMap(1rank/MPI2ranks), TestTPSIntegration(1rank/MPI2ranks). NewKokkosKernels5.2.0 fetched/configured bymasterCMake; sourceworkaround applied asdefinedupstream. No build errors or new warning entries in task compile logs.
-8/8relevantC++CTestpassed (~6.8s), including bothTPSadapter/integration1/2rank variants.
-74isolatedfilesystemcasespassed on1/2ranks (42base+6nested/readonly+26completedCALL/group), successfulJSONexactpremergebaseline.
-6 info3/4/5+TRACKhandover casespassed on1/2ranks: alignedOne-turn-matrix, headingnear-integer, nur/nuy rows, eigenvalues only5, OT/SDDSannouncements only5, removednotes absent; JSONexactbaseline.
-Actualsix-cellschoolrunpassed1/2ranks; fullJSONidenticalpremergebaseline, including nonzero mechanical launch momentum and tunes.
-Diffcheck/clang-formatpassed, no conflictmarkersremain; no solver/tolerance changes beyond importedmastercode. No repositoryintegrationdriversadded.
Artifacts/logs /tmp/pr698-master-merge-{build,tps-build,ctest,report-checks,regression-main,regression-extra,new-cases}.log; /tmp/pr698-master-merge-school/rank{1,2}/{orbit.json,console.log}; /tmp/pr698-merge-{report-checks,regression-main,regression-extra,new-cases}/results.json. Current nextstep: user'sauthorization tocommit/push merge; do not publish automatically.

User authorized committing/pushing validatedmastermerge. Completed: mergecommit13303f5aa created and pushed to origin/697-cof-housekeeping. PR698 head verified updated, branchclean/upstreamsynchronized. No furtherwork pending.

## SYCL CI diagnosis — 2026-11-28 (read-only)
User linked run46116323633/job140890866918 (mergecommit13303f5aa). Job failed at ConfigureCMake, Build step skipped. Exact blocking error at fetched KokkosKernels5.2.0/CMakeLists.txt342: SYCL+IntelPVC requires BUILD_SHARED_LIBS=ON to query device memory; workflow.gpu-sycl config does not pass this and OPALX defaultsOFF. Local fetched source confirms conditional KOKKOS_ENABLE_SYCL+Intelarch+NOTBUILD_SHARED_LIBS. Proposed minimal fix: add -DBUILD_SHARED_LIBS=ON to .github/workflows/gpu-sycl.yml configure command, before dependency configuration so both Kokkos andKernels sharelibrarysetting. No source edits/commits/pushes yet. This diagnoses configuration blocker only; subsequent SYCL compile still needs CI validation. Log /tmp/pr698-sycl-job-140890866918.log, obtained with ghapi --allow-escape-sequences.

SYCL workflow fix: added -DBUILD_SHARED_LIBS=ON to gpu-sycl.yml to satisfy Kokkos Kernels 5.2.0 Intel PVC configuration requirement. Reviewed one-line diff; git diff --check passed. Committed as 3ec2aec3c and pushed branch 697-cof-housekeeping with explicit user authorization. SYCL compilation requires CI validation; no local SYCL build run.

New CI failure diagnosed (job 140899248790, head 3ec2aec3c): CUDA/NVIDIA compilation fails in unit_tests/tps/array_indexing.cpp:153; range initializer mixes explicit std::pair<int,int> and untyped braced elements, compiler cannot deduce range type. Proposed portable fix: explicit std::array<std::pair<int,int>,4> (add <array>) or spell all four std::pair types. No edits yet.

Implemented CUDA regression compile fix: array_indexing.cpp now includes <array> and uses explicit std::array<std::pair<int,int>,4> invalidShapes; all four cases unchanged. Built tps_array_indexing in build_openmp and CTest tps.array_indexing passed (1/1). Diff reviewed; git diff --check passed. nvcc unavailable locally, so CUDA confirmation remains for CI. Commit a1c784271 pushed to 697-cof-housekeeping with user authorization, updating PR #698. No numerical behavior or documentation changes.

Formatting follow-up: applied clang-format 21.1.8 (matching CI) to unit_tests/tps/array_indexing.cpp. Formatting-only diff reviewed; dry-run --Werror passed on file and changed C++ files relative to origin/master; git diff --check passed. Committed ecbdffadb and pushed 697-cof-housekeeping as explicitly requested. Prior functional test remains applicable; no behavior changes.

PR note relocation: user requested local Markdown files for PR #698 be centralized. Moved opalx-hk-state.md and opalx-hk-cdash-warning-review.md from /Users/adelmann/git into /Users/adelmann/git/opalx-documents/prs/698/. Future task-state updates belong here. Repository Markdown documentation remains in its source tree.

Closed-PR cleanup: verified PR #698 MERGED (2026-11-28T23:11:32Z), checkout clean and synchronized at ecbdffadb. Deleted standalone /Users/adelmann/git/opalx-hk clone including its build artifacts (~697 MB). Retained this archived PR documentation as recently requested. Shared OPALX checkout, manuals, school files, and remote branches untouched.
