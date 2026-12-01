# Four PR #693 review fixes — ready for review

Implemented in `/Users/adelmann/git/opalx-tps`, branch `692-add-tps-based-map-tracking-and-analysis-linear-migration-nonlinear-maps-and-split-operator-space-charge`, based on `7f4e13f18620d30761448483a409f66a5998e82b`.

**Nothing staged, committed, pushed or posted to GitHub.** The existing untracked `HANDOFF-TPS-tests.md` was left untouched. The uncommitted MATCH changes were checked against their initial SHA-256 snapshot and are byte-for-byte unchanged.

## Separate changes

| Patch | Correction | Regression coverage |
|---|---|---|
| [01-owner-snapshot.patch](01-owner-snapshot.patch) | Retain each beamline's ordered owner snapshot together with its immutable pass; stage allocation/validation before publishing. Copy, assignment, swap, clear and merge preserve the pairing. | 24 sharing/partial-sharing/publication-order scenarios on one and two MPI ranks; foreign clear/recalculation, local append/merge, rejected publication, copy/assignment/swap, retained snapshots. Existing ownerless, overlap-deduplication and owner-lifetime tests also pass. |
| [02-filter-precision.patch](02-filter-precision.patch) | Filtering preserves the representation's stored precision independently of the effective global cap. | 120 dimension/precision/cap/range combinations, subsequent arithmetic after cap restoration, source immutability, empty ranges, scalar and truncate cases. |
| [03-scalar-alias.patch](03-scalar-alias.patch) | Freeze the scalar factor before detaching or modifying coefficients. | 54 alias cases across real/complex coefficients, 1/2/6 variables, different aliased coefficients and copy-on-write states; 18 ordinary-factor cases. |
| [04-stream-delimiters.patch](04-stream-delimiters.patch) | Write explicit whitespace before exponents and sentinel fields. | 11 coefficient-exact round trips, each containing three consecutive objects; degrees 99/100/101, multiple variables, real/complex coefficients, low-order 6D polynomials and existing whitespace-delimited input. |

The four patches apply in order to the base source and reconstruct all 11 intended changed files exactly. No numerical acceptance tolerance, `MapContext` order limit, solver, physics kernel, coordinate convention or GPU execution policy changed. Nonaliased scalar arithmetic retains its coefficient operation order. The stream writer retains its existing coefficient precision and alignment; separators are now unambiguous.

Element-level attachments remain the most recently published mutable view on shared occurrences. The beamline accessors now consistently describe that beamline's calculation. The immutable pass still does not own nominal elements, as verified by the existing lifetime regression. Publication remains serialized host work; this does not introduce concurrent mutation support.

## Validation

Environment: macOS, Clang 21.1.8, Release, existing Kokkos OpenMP configuration. Used the repository's configured CMake and CTest MPI launch patterns. No dependency source edits or `SetStatistics` workaround were required for this build.

- Full build: **PASS**, no compiler warnings.
- Focused regression suite: **5/5 CTest targets PASS**, including two-rank storage tests.
- Full unit suite: **177/177 CTest targets PASS**, **9 multi-rank targets**, **90.87 s**.
- All four new regressions reject the old implementation. The three new TPS tests were compiled against the original headers and exited with failure. The ownership test was linked with the original `OpalBeamline.cpp` method bodies, using the current class declaration for ABI consistency; it fails on the reported cross-pass mismatch. These scratch checks do not modify the checkout or build configuration.
- TPS Doxygen: **PASS**, empty warning log. Public API documentation describes the corrected contracts.
- `clang-format --dry-run --Werror`, `git diff --check`, tested-source checksums and four-patch reconstruction: **PASS**.
- MATCH before/after source hashes: **unchanged**.

The initial ownership fixture used only entrance/exit reference samples, which could omit an entire private element. The fixture now samples the reference path internally so the intended partial-sharing case is exercised. The production map builder and the expected owner count were not changed.

Seven existing conditional GTest cases skipped: the optional machine-map benchmark; two aggressive-state-sync cases requiring multiple ranks; the FFT decomposition case; two pair-load-balancing cases; and the P3M parallel-only case. Exact names are in `result.json`. None of the new regression tests skipped. GPU backends were not run locally.

## Evidence and reproduction

- `result.json`: machine-readable outcome and changed-file inventory.
- `all-tests.log`, `LastTest.log`: complete verbose CTest/GTest evidence.
- `focused-tests-final.log`: new and adjacent regression evidence.
- `full-build.log`, `owner-test-rebuild.log`, `doxygen.log`, `tps-doxygen-warnings.log`.
- `tested-source-sha256.json`, `match-before-sha256.json`, `ctest-inventory.json`.
- `check_old_headers.py`, `check_old_ownership.py` and their logs/results: old implementation rejection.
- `collect_results.py`: checks final test results, unchanged sources, old failures and exact reconstruction by the four patches. It reads cached CTest inventory so it does not overwrite `LastTest.log`.

Normal validation commands, from `/Users/adelmann/git/opalx-tps`:

```sh
cmake -S . -B build_openmp
cmake --build build_openmp -j 8
OMP_NUM_THREADS=2 OMP_PROC_BIND=false \
  ctest --test-dir build_openmp --output-on-failure -V -j 8
cmake --build build_openmp --target tps_docs
```

Source changes are ready for user review before committing. The separate MATCH field-grid fix was neither merged nor modified.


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
