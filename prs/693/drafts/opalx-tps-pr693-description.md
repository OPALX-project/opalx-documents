Introduces the C++20 TPS library and migrates first-order linear map composition, storage and COF eigenanalysis to it. The runtime beamline now retains a complete immutable TPS reference pass, including ownerless field-tail intervals; overlapping owners share one segment record instead of duplicating the mathematical map.

Implements the linear migration portion of #692. The issue remains open for regression acceptance and Parts 2/3.

## Changes

- Integrate `TPS::tps` with OPALX's existing IPPL/Kokkos backend and Kokkos Kernels, including installed headers, numerical tests and Doxygen.
- Compose unique finite-difference segment maps in reference-path order. Preserve field support, overlaps, reference-plane crossings and Richardson refinement.
- Persist validated segment/combined TPS polynomials with compensated reference metadata, scoped traversal IDs and separate owner attachment ordinals. Define invalidation, retained-snapshot and Kokkos teardown behavior.
- Replace the legacy 6D Gauss–Jordan inverse/product and diagnostic kernels with TPS/Kokkos pivoted LU, transpose solves, determinant and dense products. Preserve the strict `1e-18` pivot floor and original infinity-norm condition ceiling of `1e12`.
- Adapt the fixed-energy 4D COF map to TPS for eigenanalysis, delegating its physical Jacobian to the existing LAPACK solver. Retain Newton QR, full-tune winding and spectral sampling policies.
- Remove unused compatibility code and document the coordinate, numerical and ownership contracts.

The 6D map uses mechanical slopes `(x,xprime,y,yprime,zeta,delta)`; the 4D COF section uses mechanical `(x,px,y,py)`. These conventions remain distinct. Mechanical-coordinate canonical-form residuals are diagnostics, not proof of canonical symplecticity. Newton QR retains its relative-rank policy on scaled `(M-I)`; the 6D LU policy does not replace it.

## Validation

- Local Release/OpenMP build: **176/176 CTest cases pass**, including **38 TPS-labelled cases** and dedicated one-/two-rank integration, storage and numerical tests.
- Coverage includes noncommuting composition, ownerless/overlap intervals, tabulated field maps, drift/fringe/Richardson behavior, eigenanalysis parity, pivot/condition thresholds, invalidation, ownership cycles and runtime teardown.
- Focused Doxygen builds with zero warnings; `git diff --check` passes.
- One exact dense-vs-TPS product assertion exposed a one-ULP difference. Both products are checked against an independent long-double dot product with a calculated roundoff bound; physical/finite-difference tolerances are unchanged.

CI regression acceptance is still required before merge. The external PSI COF machine benchmark has not been run locally. Higher-order OPALX map construction/analysis, device map-tracking orchestration and split-operator space charge remain outside this PR.

[Completion audit](https://github.com/OPALX-project/OPALX/blob/cd123a858878f2a89ae8dee96b5339ec7e8edaa2/src/tps/docs/part1-completion-audit.md) · [Numerical contracts](https://github.com/OPALX-project/OPALX/blob/cd123a858878f2a89ae8dee96b5339ec7e8edaa2/src/tps/docs/linear-map-algebra.md) · [Storage/lifetime contract](https://github.com/OPALX-project/OPALX/blob/cd123a858878f2a89ae8dee96b5339ec7e8edaa2/src/tps/docs/persistent-storage.md)
