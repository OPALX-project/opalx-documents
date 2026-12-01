# Completed: general Enge recurrence

## Objective and result
Implemented the general arbitrary-polynomial recurrence, tested on 1/2/4 MPI ranks locally and on LUMI HIP, then completed the unchanged 50 π mm mrad one-GPU profile and beam comparison. No map-specific optimization, buffer reuse, support change, commit or push.

- Local build and all 47 MPI launches PASS. HIP build/test 24147654 COMPLETED 0:0 in16:02; all47 launches PASS on distinct GPUs for1/2/4 ranks.
- Profile24147655 COMPLETED0:0 in11:30 including validation, nid005052. Baseline24147062, both detailed profiling enabled.
- Profile main783.889803→539.739208 s/turn (-31.146%,1.45235×); external521.739902→280.869180 (-46.17%); fringe326.467424→86.076684 (-73.634%,3.79275×).
- Allocation/release97.564242→97.652238;frames45.374252→44.894271;2D5solve114.315596→113.755618 s/turn (read exactCSV if needed).
- All131072 retained, bothRF/phase/longitudinalgates PASS. Max final relative coordinate/momentum spread difference6.5965e-12;RMS matched-particle delta/baseline spread2.31253e-9.49statscolumns×22854finite samples, identical times. Max emittance-history delta/baseline max1.953e-11. No tolerances changed.

## Implementation
Four files only: src/AbsBeamline/EndFieldModel/Enge-inl.icc,Enge.h;unit_tests/AbsBeamline/EndFieldModel/TestEnge.cpp,EngeRecurrence.md. getEngeImpl uses normalized Taylor/Horner for arbitrary coefficients/degree, exponential and inverse recurrences,stable exp-sign branch,allorders0..12. Shared symmetric/asymmetric host/device path. Both-edge signs/angular scaling unchanged. Legacy tables/helpers kept; workspace documented as scratch for getEnge,setupWorkspace before separate gN helper. No frozen input changed.

New tests cover every prefix0..12,empty/constant/linear/quadratic/degree6/degree13/negative slope,4scales,zeros,tails,independent product-rule+table references using existing128epsilon monomial bound. New tail relative testuses128epsilon without relaxing prior bounds. Existing mutation,clone,rescale,shape,guards,Asymmetric,FFA,monitor/probe/aperture,FFT tests PASS.

User asked where Kokkos is: answered and accepted(ok). Existingparallel_forEnge-inl:39→functionDevice→functionPoint→getEngeImpl markedKOKKOS_INLINE_FUNCTION. Per-particle serialrecurrence,particleparallelGPU execution. Actual LUMICache confirmsHIPON/OpenMPOFF/GFX90A. ScalarhostAPI uses same math. Explanation savedREADME. A metadata-only SSHprint used unsupported system-Python dictunion, retriedcompatibly; no build/test/simulation failures.

## Source, inputs and artifacts
Source fingerprint cc5a69f8fb3268a165d94a1c954765cb258bd076424dad8974bd6d5553e11303. Binary c33aa444e10ac16d645d837496ea6095f00c76c12845feaeaa033d1e041245ac. Tested3f9dparent+exact4overlays;all4livefiles equalfrozen;all21otherrecordedfilesunchanged. Taskdiff reviewed,clang-format andgitdiffcheckPASS.

Same131072particles,22854steps/1.250048152108turns,20ps,128×128×763fullringmesh(~128across12mbunch),batch128,RF2×60kV,0.6MeVrms,MAX_Y_POWER5. General algorithm supports allorders0..12 regardless of thisbenchmark. All22inputhashes andexecuteddeck/json matchbaseline.

README.md,comparison-summary.json,cost-comparison.csv,recurrence-comparison.png/.pdf,local-test-results.csv,collection-receipt.json andscripts here. Producer evidence under evidence/analysis/results/enge-recurrence-50-24147655. All100producer hashes and4sourceoverlaysverified;archiveSHA836d909b140320995f1f476e005490258e4033020d370febe97ef97be6695c7e.30rawfileSHArefs;largeH5/statremainLUMI.

Remote root /flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-recurrence-89288ced6-20261130. Runemittance-50/outputs/smok-24147655. Resultsanalysis/results/enge-recurrence-50-24147655. Baseline siblingfield-skips-89288ced6-20261130,profile24147062.

## Limits and completion
Single short profiling comparison with fences/nodevariation, not an unprofiled speedup or long-term tune validation. Remaining largest measured external component isallocation/release97.65s/T,thenfringe86.08s/T. No new optimization authorized here beyond recurrence.
Watch34731 ended success;taskSSH /tmp/prab-enge-recurrence-%C tocloseafterpublishingsummary. Required work complete; final shouldreportgeneralimplementation/tests/profiletable/beammetricsandlinkREADME/figure. No additional simulation required.
