# MATCH test runtime fixes — committed, pushed and documented

Checkout /Users/adelmann/git/opalx-match; branch694-add-named-match-command-part1. Published commit `53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e` (Reduce MATCH Debug regression runtimes below 30 seconds), parent5b386eb0a. Exactly4unit-test/CMakefiles committed; SHA256allcommittedblobs andworkingfiles match tested-source-sha256.json. LocalHEAD, upstreamtracking andGitHubremote/PRhead allverified atcommit. Workingtreeclean.

User explicitly authorized commit/push and updates694/699. Both descriptions updated concisely with correct59/59MATCH-related (notfull-project) validation,24two-ranktargetsperconfig,max24.66Debug/3.48Release,total116.50/17.77s. Detailedcommentreadbackverified:
- https://github.com/OPALX-project/OPALX/issues/694#issuecomment-7271013816
- https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7271014302

Changes:3-bendcommandfixturewithindependentuniformKVreference; scaleda1/16DBAfixture/oracle; separatefinite-lengthandNScoarse/fine studies repeatingNS16 forboundaryratio; CTestPROCESSORS2/4 budgets2CPUslotsperrank. All19originalGTestcasesand164assertions retained,2partitionedcasesaddedand1sourcepresenceassert. NEARandinequalitythresholds,DT,MPIflags/rankcountsandtimeoutsunchanged. Allcasesrunonceperrankconfiguration. Fullrelatedsuite59/59each,24two-rankeach,alltargets<30locally;1existingconditionalOrbitThreaderbenchmarkskipunchanged. Builds/format/diff checks pass. No productioncode/dependencies changed.

No tests rerun during publication: samevalidatedsourcesverifiedbyhash. CUDA/HIPtimingsawaitCI peruser; no CI resultsclaimed. Overlapsdeferred. Evidence:RESULTS.md,TIMINGS.md,validation.json,rawJUnit/LastTestlogs,coverage/registrationaudits,review.patch,tested-source hashes,commit-validation.json,publication.json,pre/postissue/PRsnapshots. No pendinglocalwork orrunningtaskprocesses. CMakeconfigsreconfiguresequentially because revisiongeneratorwritesasharedsourceheader.
