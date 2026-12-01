# Cyclotron field-map grid fix published

Committed and pushed [`df8c55c790cf76685f69b14dab16567ddc9433c6`](https://github.com/OPALX-project/OPALX/commit/df8c55c790cf76685f69b14dab16567ddc9433c6), **Resolve cyclotron field-map grid crossings in host RK rays**, on `694-add-named-match-command-part1` in `/Users/adelmann/git/opalx-match`.

Exactly the eight remaining source/test files were committed. The complete published source matches the validated snapshot, including the prior TPS review integration. The branch is synchronized with origin, PR #699 head was verified, and the working tree/index are clean. No source changes were introduced during publication.

## Fresh validation — 29 November 2026

- **191/191 CTest targets passed**, including **16 multi-rank targets**, in **78.25 seconds**.
- Five grid regressions passed on one and two ranks: endpoint conventions, angular/radial cell crossings against independently refined RK4, bitwise smooth-cell/Boris compatibility, finite-difference map-column accuracy, and reverse/rank agreement.
- Full Release/OpenMP build with Clang 21.1.8: zero compiler warnings.
- TPS Doxygen: zero warnings. Formatting and diff checks passed.
- Seven existing conditional GTest cases skipped; none of the new regressions skipped. Exact names are recorded in `result.json`.
- All 18 files in the integrated working-source snapshot were verified against their committed Git blobs after publication.

The previous raw validation logs were no longer present, so a fresh configure/build/full test run was performed. Configure initially encountered a stale `FETCHCONTENT_SOURCE_DIR_KOKKOSKERNELS` override referencing a deleted source directory in the TPS checkout. Clearing that single build-cache override allowed the normal declared dependency fetch to complete. No project source or new dependency workaround was changed. Dependency revisions are recorded in `dependency-revisions.json`.

## Issue update

[Issue #694](https://github.com/OPALX-project/OPALX/issues/694) was updated and its body read back exactly. It remains open. The update includes the published grid fix, latest TPS merge, fresh integrated test results and the earlier native 72 MeV PSI Ring results, explicitly dated 27 November.

The native results were not rerun for this publication: one/two-rank COF → MATCH success with identical JSON, timestep/FD checks, and 4,096-particle MOMENTS generation plus one-turn native tracking were previously recorded. The issue retains the single-bunch/static-RING/transverse-4D scope and explicitly states that the separate sector-seam analytic-SC guard blocker, generic overlaps, radial-longitudinal matching and the periodic space-charge covariance solver remain deferred. No numerical acceptance threshold was changed.

## Evidence

`result.json`, `state.json`, `all-tests.log`, `LastTest.log`, `build-fixed.log`, `doxygen.log`, `tested-source-sha256.json` and `source-sha256.json` record validation/publication. `configure.log` and `build.log` preserve the initial stale-cache failure; `configure-fixed.log` records its successful correction.

`issue-before.json`, `issue-update.md`, `issue-update.diff` and `issue-after.json` preserve the exact GitHub change. `collect_results.py` and `prepare_issue_update.py` provide reproducible evidence checks and issue text generation. No work remains for this publication request.
