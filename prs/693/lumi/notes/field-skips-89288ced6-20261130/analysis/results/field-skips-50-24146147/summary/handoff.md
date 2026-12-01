# Completed: zero-field and monitor skips

Goal achieved: implement both skips, verify 1/2/4 MPI ranks locally and on LUMI HIP, rerun unchanged 50 emittance one-GPU case without profiling, compare clean native runtime and beam diagnostics.

## Result
- Build/test 24146146: COMPLETED 0:0, 15:07; all 35 HIP MPI test launches PASS on distinct GPUs for 1/2/4 ranks.
- Benchmark 24146147: COMPLETED 0:0, 16:07 including validation. Native mainTimer 951.5 s over 1.2500481521083027 nominal turns.
- Runtime 761.1706784 vs clean baseline job 24140990 1061.559107 s/turn: 28.2969103% less time, 1.394640x speedup.
- Native external 502.940626 vs 805.568968 s/turn; 2D5 solve 113.915612 vs 113.195640 s/turn.
- All 131072 retained, both RF and longitudinal gates PASS. Maximum final relative spread difference 8.535e-10; maximum RMS matched particle difference/beam spread 3.581e-9. All 49 stats columns x22854 finite samples, matching times; maximum emittance difference/baseline max 8.394e-10. No tolerances changed.

## Changes
Six task files in source-snapshot/: ScalingFFAMagnet.cpp/.h, ParallelTracker.cpp/.h, TestScalingFFAMagnet.cpp, ExternalFieldProfiling.md. Zero B0 only skips accumulating particle field arithmetic; aperture/geometry/frames and raw overwrite getter retained. Cache monitor presence after prepared beamline; guard both ordinary and accepted-boundary monitor passes. Real monitors and passive probes retained.
Source fingerprint 3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764; binary cab5ab1b2bba9ed6cf3cf51527e419290e2b5c6eff0d35ccb5fdb2e405b10d8e. Frozen instrumentation parent +exact6overlays, not full dirty checkout. All 19 other recorded dirty files unchanged; all6livefiles equal tested freeze. Diff reviewed, git diff --check PASS.

## Tests and assumptions
35 local OpenMP launches PASS and six native tracker monitor absent/present x1/2/4 checks PASS (21 real monitor records when present,21passiveprobe records both). Initial small engineering decks were rejected for enlarged RF step/zerocharge; corrected using original20ps andtinypositivecharge. See README and retained logs. No benchmark inputs changed: all22hashes and executed in/json equal baseline,131072particles,22854steps,128x128x763mesh,batch128,RF2x60kV,.6MeVrms,MAXY5,1rank1GPU. Profiling unset/noenablemarker/noExttimers.

## Evidence and reproduction
README.md, comparison-summary.json, skip-comparison.png/.pdf, local-test-results.csv, tracker-check-results.csv, collection-receipt.json and scripts here. Producer evidence under evidence/analysis/results/field-skips-50-24146147. Archive SHA29e089b637d2fe01f92bdafed19d9162d44fc7abc02224357f1fcb6709eb85d0; all82producerhashes and6sourceoverlays verified. 30rawfile SHA references retained; rawH5/stat remain LUMI.
Remote ROOT /flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130. Raw run emittance-50/outputs/smok-24146147. Clean reference in sibling hierarchy-opt-89288ced6-20261129,job24140990. Profiled24145110 is context only,never speedbaseline.

## Limits and next step
One short run per executable, startup included; no repeated-run confidence interval or long-term NAFF conclusion. Legacy external timer asynchronous attribution can shift after skips. No remaining requested implementation/testing/analysis work. No commit/push or production/70/90jobs. Watcher28591 ended success; task-owned SSH master should be closed after publishing summary. Final response should link README/figure and give runtime/beam/test numbers.
