# Enge derivative compaction — 2026-11-26

Implemented in `/Users/adelmann/git/opalx-tps` on the existing PR #693 branch, based on e5f18a492. User authorized the tolerance correction, derivative-table compaction, numerical equivalence tests, unchanged timeout, full unit tests before committing. Push was not requested.

## Implementation and numerical implications

Enge combines identical q-table power vectors after each derivative order using exact integer addition on the host, then generates the next order from these compact terms. The existing h tables were already compact and remain unchanged. Order 12 now has 77 rows instead of 140152. Map keys establish deterministic term order. The device evaluator retains the same powers and double arithmetic; it evaluates fewer monomials, with a different summation order. Mathematical derivatives, units, input validation, kernel scheduling and MPI order are unchanged.

A compact order-12 coefficient reaches 5388768000, so the q-table host coefficients and Kokkos views now use int64_t. getQIndex returns the corresponding EngeDerivativeTable alias. Other repository code had no callers relying on its former int element type. Existing int h tables are retained. The largest q coefficient remains exactly representable in double. Power exponents are explicitly narrowed to int during evaluation, preserving the previous Kokkos::pow argument type; supported exponents are bounded by derivative order 12. Shared table copying handles both integer types and preserves rectangular zero padding. Inline Doxygen documents the coefficient formula, width and summation change.

Only the nonzero, order-zero pointer/batch comparison in each new constant-polynomial regression uses EXPECT_NEAR(..., 1e-14) instead of the four-ULP EXPECT_DOUBLE_EQ. This reuses the independent constant-value oracle's existing absolute tolerance and accommodates the observed MI300 discrepancy of 1.11e-16. Exact zero higher derivatives, canary and rejected-request checks are retained. No existing physics tolerances were changed.

## Regressions

1. Exact closed-form Faa di Bruno coefficients, derivative weights and partition counts for every q order 0..12; corresponding h checks for orders 1..12. Tests check unique q monomials, the maximum coefficient beyond INT_MAX, and exact 64-bit host/device table transfer.
2. Numerical q compaction equivalence through order 12 at five points for linear, quadratic and degree-six polynomials. Compares the backend batch evaluator against a frozen uncombined product-rule expansion and an independent long-double product-rule calculation from exp(h)'=h'exp(h) and g*(1/g)=1. The expanded reference stays on the host and precomputes powers to remain inexpensive in Debug.
3. Independent nonlinear asymmetric-end checks through order 12 at five points, including reflected derivative signs and unequal end parameters.

New numerical checks use an absolute roundoff bound of 128*epsilon_double*(1+sum_abs_terms_left+sum_abs_terms_right). The monomial L1 scale accounts for cancellation near derivative zeros. The independent expanded-reference sum uses Neumaier compensation because Apple ARM long double has no additional precision: an initial naive reference sum at order 12 had about 1.36e-6 accumulation error, while the compact evaluator matched the independent product-rule reference. Correcting reference accumulation fixed this without loosening the bound. These tests establish accuracy within the stated floating-point bound, not bitwise equivalence after reassociation.

## Validation before commit

- Full Clang 21.1.8 Release/OpenMP build succeeded; no compiler warning/error records in its log.
- All **173/173 CTest unit tests passed**, including existing two-rank LossDataSink and CyclotronProbe tests and all 35 TPS registrations. Full runtime 67.62 seconds. Established CTest/MPI launch configuration unchanged.
- Focused Enge and AsymmetricEnge registrations passed in 0.45 and 0.17 seconds respectively, including the three new regression cases (9+4 GoogleTest cases total).
- Four translation units pass strict Clang syntax checks for unused functions/variables, dangling else and return types. Commands/results retained in strict-clang-results.json.
- Doxygen XML generation for the changed Enge header succeeds with zero warnings; config and log retained. This is a focused header check, not a claim about all project documentation.
- Root clang-format and git diff --check pass; final source/test diff reviewed.
- CTest JSON confirms TIMEOUT=300 for both Enge registrations. No CMake or timeout changes.

CUDA/HIP execution and the actual MI300 Debug timeout resolution require CI; no GPU run is available on this host. The structural workload reduction is tested, but no device speedup is claimed. Remaining RF host-adapter/upstream Kokkos warnings are outside this requested change.

Committed locally as `95879c44b4198f02e9d6222b1f1044e4a22e25ec` after all checks above passed. Pushed to the existing PR #693 branch after explicit user authorization. Working tree is clean; MI300 validation remains for CI.
