# TPS review fixes integrated into MATCH

Merged the four PR #693 commits into `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`:

- `5430f4edf43e10b896e26a322a6af9073f1f72bc`: beamline owner/pass snapshot consistency.
- `2da27abd168c9f01e23ab6044e39d4dd47ffd5a3`: stored filter precision.
- `3aec08c0b79e79193d3e34ade987e44cda7eb144`: aliased scalar multiplication.
- `8c30b1066514e6699ade102f682a9c0ef5021357`: stream field separators.

Published merge: [`eabe36ea9865d013c0e569e796b1b8d5b41eb960`](https://github.com/OPALX-project/OPALX/commit/eabe36ea9865d013c0e569e796b1b8d5b41eb960), with parents `d5d49543b` and `8c30b1066`. All four original commits remain in its ancestry. Push and [PR #699](https://github.com/OPALX-project/OPALX/pull/699) head were read back and verified.

## Local MATCH changes preserved

The pre-existing seven tracked-file changes and untracked `TestCyclotronMapCells.cpp` remain **uncommitted**. They were excluded from the TPS merge commit. The original local patch is identical apart from Git blob-index headers; the untracked fixture and all nonoverlapping source files retain their original SHA-256 hashes.

The only overlapping file was `unit_tests/Algorithms/CMakeLists.txt`. Its two local map-cell registrations were saved and restored around the normal uncommitted merge; the upstream two-rank owner-snapshot test filter is also present. No stash, reset, clean or source-discard operation was used. Exact original snapshots are under `preserved/`, with before/after patches and hashes beside this report.

## Validation before committing

The complete **combined working tree**—TPS integration plus the preserved local MATCH field-grid changes—was rebuilt and tested using the normal `build_openmp` configuration and CTest launchers:

- **191/191 CTest targets passed**, including **16 multi-rank targets**, in **76.72 s**.
- Full Clang 21.1.8 Release/OpenMP build: zero compiler warnings.
- TPS Doxygen: zero warnings.
- Formatting, staged/unstaged diff checks, working/staged source checksums: passed.
- Existing seven conditional GTest cases skipped; none of the new regressions skipped. Exact names are in `result.json`.

The 191-target result includes the two still-uncommitted map-cell targets; it is not a claim that those targets are present in the pushed merge. The integration commit alone registers 189 targets, including 15 multi-rank targets. No separate clean-published-tree test run was performed. Source files did not change during commit/push, and the local working-tree snapshot remains exactly the one tested. No numerical threshold was changed.

The passing suite includes MATCH/MOMENTS, stable 6D modes, analytic 3D tensors, coordinate conversions, TPS space-charge kicks, NS/Strang transport, the existing local map-cell regressions and the four TPS review regressions. GPU backends were not run locally.

## Reviewer answer

Answered Michailis's stored-precision question in its [original PR #693 thread](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4719134040), including the merge hash and validation scope/results. The answer states that filtering retains `rep->trcOrd`, the active global cap still limits arithmetic, and restoring it no longer permanently lowers the filtered series' precision. `MapContext` order limits are unchanged. The posted body was read back exactly.

## Evidence

`state.json`, `result.json`, `all-tests.log`, `LastTest.log`, `full-build.log`, `doxygen.log`, `tested-source-sha256.json`, `staged-source-sha256.json`, `match-before-sha256.json`, `staged-integration.patch`, `preserved-local-after-merge.patch` and `review-reply-posted.json` record the integration and publication. `collect_validation.py` rechecks the cached test inventory, preserved local patch and source identities without resetting CTest's log.
