# PR693 review fixes — results before committing

Validated 26 November 2026 in `/Users/adelmann/git/opalx-tps`, branch `692-add-tps-based-map-tracking-and-analysis-linear-migration-nonlinear-maps-and-split-operator-space-charge`, baseline `fa1671564e8eba180610d8aba6fb320105ad38ea`. All five fixes are implemented and **uncommitted/unstaged**; no push or GitHub reply was performed.

> The subsequent generality audit gaps are now fixed and validated separately. See [generality-results.md](generality-results.md) for the current results and patches06/07.

## Separate fixes

| Patch | Change | Regression evidence |
|---|---|---|
| [01-sparse-stream.patch](01-sparse-stream.patch) | Preserve stream-declared degree and matching storage; remove unsafe unused degree setter. | Sparse linear/constant/zero degree3 series in1/2/6 variables; metadata, negation, addition, repeat serialization. Failed before and passed after on1/2ranks. |
| [02-scalar-filtering.patch](02-scalar-filtering.patch) | Correct filter lower bound to retain order-zero scalar coefficients. | Direct filter/truncate and x²/linear map composition with0/2/-3, output orders0/1/2/EXACT. Failed before and passed after on1/2ranks. |
| [03-vector-truncation.patch](03-vector-truncation.patch) | Return projected vector, retain original and precision metadata. | Truncate mixed quadratic/linear/scalar components to0/1/2/3; exact evaluations, dimensions, variable count and unchanged original. Failed before and passed after on1/2ranks. |
| [04-enge-config-cache.patch](04-enge-config-cache.patch) | Invalidate all host mirrors after configuration replacement; document caller serialization. | Warm order12 cache, replace independently allocated config, compare scalar/forced mirror/batched evaluation at orders0/3/6/12. Failed before and passed after. |
| [05-append-map-invalidation.patch](05-append-map-invalidation.patch) | Skip all-element invalidation scan when no published pass exists. | New ownerless-pass invalidation plus64 unmapped appends; existing shared-owner attachment invalidation retained. Both one-/two-rank map lifecycle targets pass. Performance guard verified by code inspection; no timing-threshold assertion. |

The patches apply in order01–05 to the baseline. Their combined result was verified byte-for-byte against all10 changed files in a temporary baseline copy. [patch-manifest.json](patch-manifest.json) records changed files and SHA256 checksums. They are ready for separate commits after review; the real Git index remains untouched.

## Validation

- Full Release/OpenMP build with Clang21.1.8: **PASS**, no compiler warnings found in [full-build.log](full-build.log).
- Complete configured suite: **173/173 CTest entries PASS**, including **nine two-rank MPI entries**, in61.29s. `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j2`. See [all-unit-tests.log](all-unit-tests.log) and [validation.json](validation.json).
- Five new GoogleTest regression cases use existing CTest executables, so the CTest entry count stays173. All first three TPS regressions run in TestTPSIntegration and TestTPSIntegrationMPI. The new append regression also runs in TestTransferMapStorageMPI.
- clang-format dry-run with Werror and git diff --check: **PASS**. Final source/test diff reviewed.
- TPS Doxygen target: **PASS, zero warnings**. See [doxygen.log](doxygen.log).
- No OPAL input files executed by unit tests. No physics formulas, numerical tolerances, RNG, MPI reductions, launch pattern or execution-space selection changed. New Enge comparisons use the existing1e-12*max(1,abs(reference)) tolerance.
- GPU hardware was not tested locally. The Enge host-mirror regression deliberately exercises that path on CPU through narrow private friend test access; production dispatch and public APIs remain unchanged. ASan was not run, as previously deferred.

The two initial fixture compile errors in fix5 used abstract Beamline and an incorrect DriftRep length setter; they were corrected to the repository's DummyBeamline/getGeometry fixture conventions before final validation. Earlier failing logs are retained for audit; the final full build and suite are passing.
