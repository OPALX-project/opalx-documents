# Completed: general scratch-buffer reuse

## Goal achieved
Implemented per-container general scratch reuse; tested1/2/4MPI onlocalOpenMPandLUMIHIP;completedunchanged50oneGPUprofile andcomparedEnge baseline24147655. No commits/pushes or additional production/70/90cases.

## Final results
- Final local59launches PASS; HIPbuild/test24148546 COMPLETED0:0 in4:33,all59launchesPASS,distinctGPUsperMPIrank.
- Profile24148547 COMPLETED0:0in9:03includingvalidation,nid005030. 131072particles,22854steps/1.250048152108turns,profilingenabled.
- Main 539.739208→407.264311s/T: 24.5442%less,1.325280×profile speedup.
- External 280.869180→155.993991s/T;setup/release97.652238→2.817011;fringe86.076684→61.093647;frames44.894271→42.574360.
- All131072retained,RF/phase/longitudinalPASS;49statscolumns×22854finite matchingtimes/IDs. Maxrelativefinalspread6.655898e-12;RMSmatchedparticledelta/width2.265692e-09;emittancehistorydelta/baselineMax2.033347e-11. No tolerancechanged.

## Code and decisions
9files: Utilities/ExternalFieldScratch.h/.cpp+CMakeLists;PartBunch/ParticleContainer.hpp;ScalingFFAMagnet.cpp/.h;TestScalingFFAMagnet.cpp;FieldScratchReuse.md;ExternalFieldProfiling.md. Oneworkspacepercontainer(notpermagnet/global). High-watergeometryarraysandflatderivatives,exactactivepointerwrappedviews,geometry/phi/fieldfullyoverwritten,activederivativesclearedasyncdefaultqueuepreservingoldinitsemantics. Growth/releasefencepriorusers;containerdestructorbodyreleasesbeforeattrs. Allocs/out-of-lineinlibopalx;rawgetterusestemporaryworkspace. No fieldformulas/support/fringealgorithmmodified. Serializeddefaultqueuecontractdocumented.

Three new tests(ScalingFFA29total):extents/layout/capacity/noallocwarm/growth/shrink/order/release/invaliddims/queuedlifetimes;bitwisecachedvsfreshacrossTanh,arbitraryEnge,Asymmetric,genericfallback/counts/emptyranks/orders;independentcontainersandconsecutiveelementcalls. Other59matrixsuitescoverParticleContainer,MultiContainer,allEngeorders0..12anddeg13,completefields,monitors/probes/apertures,FFT2D5. Format/diffcheckPASS;diffreviewed;all9currentfiles equalfrozen;20otherrecordedfilesunchanged.

## Corrected test fixture / preserved history
Firstbuild24148252was canceledinnewFallbackTanhfixture:scalarTanhreenteredvirtualbatchedfallback recursively(lowerorders),excessiveGPUtestwork,notproductionfailure. Dependent24148253neverran. ReplacedfixtureonlywithdirectanalyticFallbackPolynomialandexplicitbase-batchforwarder;intermediatecompilecaughtmissingpurevirtualforwarder,fixedbeforetesting. Local59reranPASS. RetryinstallerprovedONLYTestScalingFFAMagnet.cppchangedbetween449andfinala08;allproductionobjectsreused. Entirefinal59HIPgatereranPASS. Oldlogs/sourcearchives/accountingunderfailed-attempts/fixture-recursion. No tolerancesrelaxed.

## Provenance and reproduction
Sourcea08cb9b0e3b77212de780aef719b2e031fae8566c4f9caeb41debf1af79f926d;binary11c335241ca7a6010b22ffd3d15caca69dc904adfbcccfcfb9e2e7479f451389. Testedcc5Engeparent+exact9overlays. All22inputhashes+deck/jsonbytesmatchbaseline. Same20ps,128×128×763fullring(~128cellsacross12mbunch),batch128,RF2×60kV,.6MeVrms,MAX_Y_POWER5,1MPI/1GPU/7CPU/64GiB/OMPBLAS1.

README.md,comparison-summary.json,cost-comparison.csv,scratch-comparison.png/.pdf,local-test-results.csv,reviewed-task.patch,collection-receipt.json. Reproduceanalyse.pythenwrite_report.pywith~/.venv-h6. Localanalysispathtypo(oldfoldername)fixedbeforegeneratingresults;no simulationfailure.

RemoteROOT /flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/scratch-reuse-89288ced6-20261130;runemittance-50/outputs/smok-24148547;resultsanalysis/results/scratch-reuse-50-24148547. Baseline siblingenge-recurrence-89288ced6-20261130/profile24147655. ArchiveSHA717a2e055c466dab57b400446f55157bb0df2a26e14d067489d74d3e3876c33e;139producerhashes+9overlays+workflowverified;30rawfilehashrefs;largeH5/statstayLUMI.

## Limits / completion
Bothrunshavecompleted-deviceprofilingfences;singlerun/node/timingvariation,no unprofiled speedupclaim orlongtermtunes. Fringealgorithmunchangedbutitsstagedurationfell29%;cache/locality/queuevsnodeeffectnotseparatedwithouttrace. Retainedarraycleanupoccursatcontainerend,notperelement. No more requiredwork. Watch70213endedCOMPLETE;ownSSH/tmp/prab-scratch-reuse-%C tocloseafterpublishingsummary. Finalresponsegive59CPU/HIPtests,profiletable,beammetrics,linksREADME/figure.
