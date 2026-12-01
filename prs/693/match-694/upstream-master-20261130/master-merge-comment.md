## Upstream master merged; full validation passed

Pushed [5b386eb0ad](https://github.com/OPALX-project/OPALX/commit/5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0) to `694-add-named-match-command-part1`, merging upstream master [89288ced69](https://github.com/OPALX-project/OPALX/commit/89288ced694b96d0f50e71c69469f49ae57264e3) into the MATCH branch.

Master takes precedence in the COF conflict: input protection includes completed CALL files and spelling/symlink/hard-link aliases; atomic output replacement preserves mode/group and applies the normal creation umask. MATCH retains its independent lattice/species snapshot, typed optics and shared JSON serialization. The named FILE deleter carries forward the portability-warning fix.

Regression coverage checks input-alias rejection before tracking, retained registration after FileStream closes, new-file permissions, replacement metadata, JSON identity and preservation after a failed rerun. The existing native orbit solves are reused; no OPAL input decks or field-map files are run inside unit tests.

| Configuration | Passed CTest targets | Passed two-rank MPI targets | Full-suite wall time |
| --- | ---: | ---: | ---: |
| Clang 21.1.8 Release/OpenMP | 199/199 | 20 | 129.26 s |
| Clang 21.1.8 Debug/OpenMP | 199/199 | 20 | 320.71 s |

Seven pre-existing conditional GTest skips are unchanged; no CTest targets or new regression cases were skipped. Focused Release COF/MATCH: **6/6**, including three two-rank targets. All four long native Debug COF/MATCH targets passed in **198.24–202.64 s**, within the existing **300 s** timeout. Both incremental builds were warning-free; clang-format, whitespace checks and TPS Doxygen passed with no Doxygen warnings.

Numerical tolerances, timeouts and MPI launch patterns are unchanged. **CUDA/HIP/SYCL validation remains for CI. Overlapping elements remain deferred.** This updates the implementation tracked in #694 and PR #699.
