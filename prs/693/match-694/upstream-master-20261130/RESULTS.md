# MATCH integration of upstream master

Checkout: `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`.
Merge parents: MATCH `3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb` and upstream master `89288ced694b96d0f50e71c69469f49ae57264e3`.

## Resolution

Master takes precedence. The single textual conflict in `src/Track/CofCmd.cpp` is resolved by keeping upstream's input-alias validation and protected atomic writer, including completed CALL-file history, output mode/group preservation, umask-respecting creation, and the final alias recheck. COF calls that protected writer. MATCH's retained lattice/species lifetime, typed optics snapshot and shared JSON serializer remain integrated. A named FILE deleter retains the preceding warning fix without changing upstream's output behavior. The other five upstream files exactly match master.

## Regression coverage

C++ fixtures test main/CALL input rejection, spelling/symlink/hard-link aliases, and retained registration after closing FileStream. The two existing native COF/MATCH cases additionally check replacement mode/group, normal creation permissions, JSON identity and preservation after failed rerun. They reuse their existing orbit solves. No input decks or field-map files are run by these tests. No physics, tolerance, timeout, launch-pattern or overlap-policy changes.

## Validation

| Configuration | Passed CTest targets | Passed two-rank targets | Wall time [s] |
| --- | ---: | ---: | ---: |
| Release/OpenMP | 199/199 | 20 | 129.26 |
| Debug/OpenMP | 199/199 | 20 | 320.71 |

Both builds use Clang 21.1.8 and the existing MacOSX26.2 SDK/toolchain. Their incremental build logs contain no compiler warnings. Focused Release COF/MATCH suite: 6/6 targets passed, including three two-rank targets. All four long native Debug COF/MATCH targets passed in 198.24–202.64 s with the original 300 s timeout. Seven pre-existing conditional GTest skips occur in each full suite; these are listed in `validation.json`. No CTest target is skipped. TPS Doxygen built with an empty warning log. clang-format dry-run and git diff whitespace checks passed.

Commands (from checkout):

```sh
cmake --build build_openmp -j 8
cmake --build build -j 8
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build --output-on-failure -j 8
cmake --build build_openmp --target tps_docs
```

JUnit, full LastTest logs, test inventories and parent diffs are retained alongside this file. CUDA/HIP/SYCL execution is not available locally and remains for CI. ASan remains deferred as requested. Pushed on user instruction; remote branch and PR #699 head verified at `5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0`.

Local merge commit: `5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0`. Working tree clean; upstream master is an ancestor. Pushed and verified.

Publication verified by read-back: [#694 update](https://github.com/OPALX-project/OPALX/issues/694#issuecomment-7269474741) and [PR #699 update](https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7269475268). Both descriptions were also updated.
