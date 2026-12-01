# Four review fixes — active

Goal: fix four review6085264970 findings separately in /Users/adelmann/git/opalx-tps, with regressions and complete unit/MPI suite; show results before committing. No commit/push/review reply authorized. MATCH source untouched; hashes captured in match-before-sha256.json. TPS starts7f4e13f18 with untracked HANDOFF-TPS-tests.md, preserve it. Planned independent patch records:01beamline owner/pass snapshot;02filter stored precision;03scalar multiply alias;04stream delimiters. Preserve immutable pass owner-lifetime behavior, context limits, numerical thresholds and serialized valid input compatibility. Use normal build_openmp and existing CTest MPI pattern. Need inspect actual build configuration, implement each with focused tests, full build/tests/Doxygen/format/diff review, capture patch+evidence and final report.


Four fixes implemented, not yet validated. 01beamline-owned ordered snapshot stored/copied/swapped/cleared together with pass; stageallvalidationallocationsbeforeswapping,elementattachmentsremainlatest. ExtendedexistingOrbitThreaderfixturewith48sharing/partial/publication-ordercases pluscopy/assignment/swap,foreignclear/recalc/localappend/merge,invalidpublicationrollback;addedcaseexistingMPIstoragefilter.02filterusesrep->trcOrd,120dimension/precision/cap/rangecases+scalar/truncate.03freezefactorbeforeunique,54double/complexaliascases+18ordinary.04explicitexponent/sentineldelimiters,11coefficient-exactroundtrips3consecutiveobjects incl99/100/101and2var100/6var2+oldformat. Dedicated3TPSregressionsregistered. Separatepatchseries01–04storedhere, noindexchanges/commit. ExistingbuildwasconfiguredReleaseClang21OpenMP,dependency/OPALXlibsnotpresentatstart; fullcmakebuild-j8running(session22736),last~73%noerrors. Do noteditcompilingfilesuntilbuildfinishes. Needfocusedtestsifbuildsuccess, thenfullunit/MPI+Doxygen+format+diffreviewandMATCHhashverification. Noactualinputrunsrequired,newfixturesC++only. NoMATCHchangesmade.


FullClang21OpenMPrebuildPASSnoerrors/warnings, noSetStatisticsworkaroundrequired. TPSDoxygenPASSzerowarnings. Firstfocusedtests3TPSPASSbutownership1/2rankfixturefailed:twoendpointreferencesamplescouldskipwholeprivateelementwhenexitcoincideswithfinalsample. Correctedfixturetosupply9interiorsamplingpoints(notproductionalgorithmchange/expectationrelaxation); rebuiltTestOrbitThreader+TestTransferMapStorageMPI. Finalfocusedrunning(sessionlasttool), thenfull177targetsifPASS. Correctscenariocount24,not48:6sharingways*2partial*2publicationorders. New3TPSregressionsalso beingcompiledwithpre-fixHEADheaderstodemonstrateregressionfailingbaseline, via check_old_headers.py(session21772). Thiscachesinventorybeforefinalfulltest; donotctestshow-onlyafterfulltestsorLastTestoverwritten. Updated01patchafterfixturechange; verifyseriesagainlater. NoMATCHfileschanged, nocommits.


Completed, awaiting user review before any commits. Allfourfixesseparatevalidatedpatchseries01–04reconstruct11intendedfilesexactly. Final fullCTest177/177PASS9multi-rank90.87s, focused5/5PASS, ownership24scenarios1/2ranks. All4newregressionsfailpre-fixcode:3oldTPSheadersrunexit1;ownershiporiginalmethodbodies(currentlayoutdeclarationforABI)exit1expectedmismatch. Compiler0warnings,TPSDoxygen0warnings,format/diffPASS. Existing7conditionalGTestskipsdocumented,noneskippednewtests. NoSetStatisticsworkaround/dependencyeditsneededOpenMPbuild. Correctedonlytestfixtureinteriorreference-samplingafterinitialownershipcasefailure,noalgorithm/tolerancechange. BaselineSHA7f4e13f18unchanged,indexempty,nocommit/push/GitHubreply. MATCH8workingfileshashesunchanged. ExistingTPSuntrackedHANDOFF-TPS-tests.mduntouched. RESULTS.md,result.json,all-tests.log,LastTest.log,collect_results.py,tested-source-sha256.json,patchesandold-codeevidenceallstoredhere. No remaining required work before final results. Do not commit or push without further user instruction.


User authorized four separate commits, push PR693 branch and replies to Michailis with hashes/tests. Publication started. Source/MATCH hashes verified unchanged, remote PR and fetched origin at validated base7f4e13f18, index empty. Use cached patch series sequentially; preserve untracked HANDOFF and MATCH. Track publication.json after each successful mutation. No new tests needed if final committed blobs match tested source.


## Publication completed

User authorized four separate commits, push and replies after the validation above. Published commits:

- `5430f4edf43e10b896e26a322a6af9073f1f72bc` — Keep beamline owner views with their published map pass.
- `2da27abd168c9f01e23ab6044e39d4dd47ffd5a3` — Preserve stored TPS precision when filtering.
- `3aec08c0b79e79193d3e34ade987e44cda7eb144` — Freeze aliased TPS scalar multiplication factors.
- `8c30b1066514e6699ade102f682a9c0ef5021357` — Separate TPS stream coefficients and exponents.

Pushed PR #693 branch; remote and PR head verified at 8c30b1066514e6699ade102f682a9c0ef5021357. Final committed blobs exactly match the tested snapshot: 177/177 CTest targets passed, including 9 multi-rank targets. No source changed during publication, so no redundant test rerun was needed.

Replies posted and read back in all four review threads:

- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4718999546
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4718999826
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4719000099
- https://github.com/OPALX-project/OPALX/pull/693#discussion_r4719000431

MATCH source hashes remain unchanged. Tracked working tree/index are clean; pre-existing untracked HANDOFF-TPS-tests.md is preserved. No MATCH commit, push, merge or issue change was performed.
