# MI300 diagnosis after e5f18a492 — 2026-11-26

Verified GitHub status on e5f18a4923c8dc1eedcec791dd504822816e9b54: OpenMP and GH200 succeed, MI300 fails. Test output paths confirm build-e5f18a49. All nine current PR builds compile without errors. OpenMP and GH200 each pass all 173 tests in Release one/four rank and Debug one rank configurations. Their captured build warnings are zero; GH200 retains one configure warning per build.

## Failures

MI300 Release one/four rank builds 4639225/4639223 pass 172/173 tests. Both fail only TestEnge.HighestSupportedOrderFitsWorkspaceAndIsReleased at line 201, the new raw pointer versus batch EXPECT_DOUBLE_EQ. Values are -0.099667994624955791 and -0.09966799462495568, a difference of 1.1102230246251565e-16 (8 ULP at this magnitude). GoogleTest double equality allows 4 ULP. Both values satisfy the existing independent constant-polynomial oracle at 1e-14. This is an overly strict cross-path regression assertion; the evidence does not show a physical discrepancy or failed bounds check. The exact-zero derivative checks and canary pass in Release. AsymmetricEnge passes Release.

MI300 Debug build 4639236 passes 171/173 tests. TestEnge and TestAsymmetricEnge time out at 300.28/300.20 seconds, respectively, after entering the new highest-supported-order cases. No assertion or memory-access failure is reported before termination. These are timeouts, not evidence of a crash.

The legacy q-table generator expands rather than combines duplicate derivative monomials. The reproducible exponent-transition diagnostic count_enge_terms.py gives 140152 rows at order 12, but only 77 distinct exponent vectors. The final-order loop alone makes 1821976 power calls per end evaluation, in addition to lower orders. The new cases repeat the expensive evaluation through batch, scalar, pointer and canary paths. This workload is a plausible explanation for Debug timeouts; exact device profiling has not been performed. The host pointer fallback may also evaluate scalar prefixes repeatedly on inaccessible-memory backends. Do not claim a reproduced HIP performance profile from local CPU results.

## Warnings

Each current MI300 build has 50 captured diagnostic records (the reporting cap). 46 records refer to unused parameters in the device-compiled bodies of src/Algorithms/TrackReferenceStep.h HostPolicy. One is an unused A0 variable in upstream KokkosBatched_Getrf_Serial_Internal.hpp; the remaining three are its template-instantiation notes, including LinearSolve.hpp and TpsLinearMapAlgebra.cpp. These are not new TPS arithmetic errors. The former Enge uninitialized, conditional assertion, signedness and iterator diagnostics do not appear in this captured set; the cap prevents a completeness claim.

## Recommended correction

Use the existing documented absolute oracle tolerance for the nonzero constant value across scalar/pointer/batch paths, while retaining exact zero higher derivatives and exact canary checks. Address the Debug workload without increasing timeout or suppressing tests. Combining identical q-table monomials, as already done for h tables, is a candidate but changes floating-point summation order and needs a dedicated numerical equivalence review and regression validation before implementation. Clean up HostPolicy unused parameters separately; do not modify fetched Kokkos sources to suppress its warning.

No source edits, commits or pushes made during diagnosis; existing tests were not rerun for this read-only investigation. Raw GraphQL responses and query are saved in this directory. Direct test pages: https://my.cdash.org/tests/611849787 and https://my.cdash.org/tests/611856648 .
