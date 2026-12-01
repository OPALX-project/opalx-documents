# Generality gaps fixed — results before committing

26 November 2026. Working checkout `/Users/adelmann/git/opalx-tps`, branch `692-add-tps-based-map-tracking-and-analysis-linear-migration-nonlinear-maps-and-split-operator-space-charge`. HEAD remains `fa1671564e8eba180610d8aba6fb320105ad38ea`. Changes are unstaged and uncommitted; no push or review reply was performed.

## Two separate fixes

### 06 — general filter interval contract

[06-general-filter-ranges.patch](06-general-filter-ranges.patch) extends the earlier scalar correction into a complete interval projection:

- Require0<=low<=high; reject negative/reversed bounds before allocation/index lookups. Vps validates even when empty.
- Intersect the interval with the stored component degree. An empty intersection returns a zero with the same variable count and precision, and degree min(high,storedDegree).
- Compute copy indices only inside that intersection, independent of unrelated cache growth.
- Own the output representation through a Tps object during copying so exceptions release it.
- Vps::truncate delegates to filter(0,trunc), sharing validation and projection semantics.

Regression coverage checks cold and warm seven-variable caches, scalar/retained-variable constants, variable counts0/1/2/6, stored degrees0/1/3/5, all valid low/high combinations0..7, EXACT bounds, finite precision metadata, nonmutation and mixed-degree vector components. Invalid scalar/vector/empty-vector ranges throw consistently. The safe cold-cache regression FAILED before and PASSED after on one/two ranks (06-before.log,06-after.log). Warm undefined copies were never executed on the old code.

### 07 — conservative shared-owner invalidation

[07-shared-beamline-invalidation.patch](07-shared-beamline-invalidation.patch) preserves existing shallow element-sharing semantics and tracks potential aliases:

- Copy construction marks both nonempty lists; copy assignment uses copy/swap.
- Merge marks both lists and self-merge snapshots its input; swap carries the alias flag with the occurrences.
- Appending skips attachment invalidation only when there is neither a local pass nor potential sharing.
- Clear does not erase alias knowledge: a sibling can publish new attachments later.
- Existing immutable pass handles stay readable snapshots. Sharing and clearing behavior are documented in the API; host setup copies/mutations remain serialized.

Regression coverage exercises seven sharing routes in both publication directions: copy, assignment over an existing list, merge into an empty list, copy/swap, transitive copies with temporary destruction, merge with an independent owner, and self-merge. Every route checks initial publication, append invalidation, clear/republish and second append. Existing ownerless-pass and shared-overlap coverage remains. One-/two-rank regressions FAILED before the fix; final OrbitThreader, TransferMapStorageMPI and DeviceExternalField targets PASS (07-before.log,07-final-after.log).

Performance tradeoff: fresh unshared map-disabled construction retains the constant-time guard. Potentially shared lattices scan conservatively, even after aliases die; this deliberately favors correctness over trying to infer attachment absence from a null local pass. There is no timing-threshold assertion or claim of constant-time appends for aliased lattices.

## Final validation

- Full Release/OpenMP build, Clang21.1.8: PASS; no compiler warnings found in [generality-current-full-build.log](generality-current-full-build.log).
- **174/174 current CTest entries PASS**, including **nine two-rank MPI entries**,10.49s. [Full log](generality-current-all-unit-tests.log), [machine-readable summary](generality-validation.json).
- Our three additional GoogleTest cases use existing executables. A concurrent separate TPS test addition raised the current CTest count from173 to174; it is included in the final run. Two filter cases run through TestTPSIntegration/MPI; the ownership case runs through TestOrbitThreader/TransferMapStorageMPI.
- Isolated original audit scenarios now PASS on one/two ranks: [summary](generality-audit-after.log), [commands](generality-audit/commands.json). Historical failures and old bound-inspection evidence remain in generality-audit-before/. The updated probe checks actual safe projections rather than asserting the old implementation's invalid bounds.
- clang-format dry-run/Werror, git diff --check and final source/test review: PASS.
- TPS Doxygen: PASS, zero warnings, [log](generality-doxygen.log).
- All seven sequential patches01..07 apply to the baseline and reproduce the our11 changed files exactly. [Manifest](patch-manifest.json) records checksums and paths. The new fixes06/07 are separate from each other and from the first five fixes. Concurrent additions to unit_tests/tps/CMakeLists.txt and the comprehensive TPS test/docs were preserved untouched and are excluded from our patch series.

No physics formulas, tolerances, RNG, MPI reductions, launcher patterns or execution spaces changed. Tests use C++ fixtures only. GPU hardware was not tested locally; ASan remains deferred. The separate Enge mutable-view ownership policy concern was outside these two requested fixes and remains documented in the audit.

A prior complete173-entry run also passed (84.23s) before the concurrent test addition. After detecting it, the current full build and all174entries were rerun successfully. Our11 captured source/test files remained byte-identical throughout; the real Git index is empty and HEAD unchanged.

## Publication update

User explicitly authorized separate commits, push and replies. All7fixes now committed and pushed; all5review-thread replies posted and read back. Remote head aa3313f99f27fe0207513798add007516fb61ae8. Concurrent4files unchanged, excluded from commits. See [published-results.md](published-results.md) for hashes and reply links. No remaining publication work.
