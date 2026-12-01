# MATCH test timing baseline — measured and reported

User reports timeout in TestMatchCmdKv_PreservesRetainedCofSnapshot and requires targets <30 s. Latest explicit request: run all MATCH-related tests locally and report their times. Baseline complete; no fixture/source changes made yet. Source /Users/adelmann/git/opalx-match, clean published HEAD 5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0.

Ran 47 selected related CTest targets per configuration, including 18 two-rank targets in each. Scope covers commands, covariance/KV, analytic SC tools, samplers, COF/maps, cyclotron and boundary support. Exact inventory/selection recorded. Clang 21.1.8 existing Release build_openmp and Debug build. Configurations ran sequentially; standard launcher with OMP_NUM_THREADS=2, OMP_PROC_BIND=false, ctest -j8. No build/test competition across configurations. Existing 300 s target timeouts retained to measure baseline, not offered as meeting new <30 s requirement.

Release: 47/47 pass, total16.63 s, all targets <30 s; slowest16.6147 s DBA MPI.
Debug:47/47 pass, total201.77 s, SIX targets exceed30 s:
- Snapshot:201.750 s one rank /201.457 s two ranks (Release13.3779/13.4181).
- Failed reruns:200.881/200.678 s (Release12.3302/12.4493).
- DBA KV:87.6864/90.3013 s (Release16.4805/16.6147).
All other41targets <=14.1031 s in Debug. One pre-existing conditional GTest skip in OrbitThreader benchmark, same both configurations. No CTest target skipped or timed out locally. Source worktree remains clean; no commit/push.

Evidence: TIMINGS.md full47-row comparison, timings.csv, summary.json, JUnit XML, complete LastTest logs, inventories/selection, reproducible report_timings.py (use ~/.venv-h6). No current task processes remain running.

The <30 s requirement is not yet met in Debug. Follow-up needs cheaper native COF/MATCH fixtures and DBA regression workloads while keeping ownership/numerical assertions and existing launch pattern; no optimization has been applied during this requested measurement step.
