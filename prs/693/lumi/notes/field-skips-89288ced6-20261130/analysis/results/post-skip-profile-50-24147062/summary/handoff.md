# Completed: post-skip one-GPU profile

## Goal achieved
Run current tested zero-field/monitor-skip build on LUMI,50 π mm mrad,1rank1GPU,unchanged 22854step/1.25turn input,profile enabled; report remaining fringe/buffer/frame costs before scratch reuse. No source optimization/rebuild/newMPItests/70/90production/commit/push.

## Results
- Profile job24147062 COMPLETED0:0,16:37 including validation,nid005028. Existing build/test24146146 previouslyPASS35HIPlaunches1/2/4ranks. Same executable as clean24146147;binary cab5ab1b2bba9ed6cf3cf51527e419290e2b5c6eff0d35ccb5fdb2e405b10d8e;source3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764.
- Profile total783.889803s/T;external521.739902s/T. Clean761.170678s/T,+2.98476% observed with profiling (fences+node/single-runvariation,not optimization).
- Fringe326.467424s/T=62.57283%external/41.64711%total.
- Allocation69.701315+release27.862927=97.564242s/T=18.69979%external/12.44617%total.
- Frames22.127148to-local+23.247104to-bunch=45.374252s/T=8.69672%external.
- OtherFFAarithmetic23.118309s/T;candidate22.943116s/T.
- ZeroFFA andmonitorpass0,nonzeroFFA449.102700s/T. All23stage rows expected.
- ValidationPASS:131072retained,bothRF/longitudinalgatespass,49statscolumnsx22854finite matchingtimes,allfinalIDs/time matchedclean. Maxrelativefinalspread1.016e-11,RMSmatchedparticle/width2.481e-9. No toleranceschanged.

## Artifacts
README.md,cost-summary.json,remaining-costs.csv,ranked-costs-per-turn.csv,profile-comparison.csv,remaining-external-costs.png/.pdf;reproduceanalyse.py thenwrite_report.py using~/.venv-h6.
Evidence under evidence/analysis/results/post-skip-profile-50-24147062. ArchiveSHA5787c2b5cb1df332565c609e9304f230d39173319be2048c9999fc8ad4e08c79,84producerhashesPASS,6sourceoverlays equaltestedfreeze,localworkflowexactremote.30rawfilehashrefs,rawH5/statstayLUMI.
Remote root /flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130;workflowpost-skip-profile-20261130;runemittance-50/outputs/smok-24147062;resultsanalysis/results/post-skip-profile-50-24147062.
watch55399endedsuccess. OwnSSH /tmp/prab-post-skip-profile-%C toclose afterpublishingderivedsummary. Needfinalrespondtable/figureandbriefvalidation+measurementlimits,no more requestedwork.

## Interpretation
Scratch reuse targets97.6s/Tprofilecost(12.45%total),notguaranteedfullsaving. Fringe326.5dominates;nextsupportmask/compactionbeforederivativesusingexactexistingboundaries. Candidate redesignlowerpriority. Disjoint componentbars only;do notaddinclusiveparentFFA/pass costs. Aperturesoutsideexternal. One shortprofile,no long-termNAFFclaim.
