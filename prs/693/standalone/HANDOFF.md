# Critical review complete — 2026-11-24

Goal: review readability, documentation and unused code in /Users/adelmann/git/opal-tps. Completed working-tree cleanup; baseline source/license files untouched. Standalone directory is not a Git repository. No OPALX changes, commits or pushes.

Changes:
- .clang-format: consistent four-space working C++ formatting; applied to src/tps, tests and examples only. Legacy RCS metadata removed while copyright notices remain.
- PreparedMap.hpp: split constructor into named buildPlan/ensureNode/upload phases; preserve parent construction/evaluation order, detached mirrors, queue copies/fence, immutable Views and exception behavior.
- Error.hpp replaces src/tps/Utilities's nine .h/.cpp pairs. Error replaces ClassicException, preserves runtime_error/where semantics. Seven meaningful derived categories/messages retained. Unused ArithmeticError intermediate base removed; no working throw/catch site required it. CMake keeps original exception sources only for TPS_USE_BASELINE. Existing tests catch Error; OPALX's global ArithmeticError remains unaffected.
- TpsSubstitution becomes a documented zero-initialized aggregate. Default TpsMonomial forwarding special members and Array1D/2D empty destructors. Remove unused scalar math using declarations, vector/cstring includes and a redundant empty statement.
- TpsMath.h now includes its implementation dependencies directly; HostStorage explicitly includes stdexcept/string.
- CMake compiles every installed header independently (22 headers). tests/public_api.cpp instantiates sqrt outside the umbrella and checks typed Error metadata. Existing tests/examples retain code tokens except the intentional base-class rename; no numerical tolerances changed.
- Legacy declaration comments now reach Doxygen; stale indexing/error names corrected. Document unmanaged array View lifetime, device recurrence/buffer contracts, preparation errors and Matrix scalar identity shift.
- docs/code-review.md records addressed findings, deliberately retained used classes and prioritized residual concerns. README, docs/mathematics.dox and Doxyfile updated; new error_contracts/code_review pages.

Validation:
- All 27 CTest cases pass Apple Clang Serial Release, GCC15 OpenMP Release with OMP_NUM_THREADS=1 and 2, Serial Debug ASan+UBSan, and C++23 Release. All independent headers compile in these builds.
- Sanitizers: ASAN_OPTIONS=detect_leaks=0 (platform leak detector unsupported), UBSAN_OPTIONS=halt_on_error=1.
- Fresh baseline build in /tmp/tps-review-baseline passes 3 tests, including its two historical WILL_FAIL regressions; no new working tests accidentally enter baseline configuration.
- Fresh installed package /tmp/tps-review-install consumed with find_package(TPS)/TPS::tps in /tmp/tps-review-consumer: prepared evaluator and independent elementary/error API tests both pass.
- Doxygen target tps_docs succeeds, warning log is zero bytes. clang-format --dry-run --Werror passes across all working C++ sources.
- Reviewed actual source changes against /tmp/tps-review-before. Token comparison (ignoring comments/format/includes/error rename/unused using statements) finds only the intended phase extraction and defaulted special members/aggregate changes. Core numerical expressions and existing test expressions unchanged.
- All 40 baseline source/license files compared byte-for-byte against OPALX Git revision 1c440f70a1c85aa4bfc20d415fbf3725144a5e98. Finder added baseline/.DS_Store during the session; metadata is excluded from source comparison and left alone.
- Build/test/docs logs: /tmp/tps-review-*.log. There is a GCC15 aggressive-loop-optimizations warning in inlined ranges::sort/SliceIterator on a four-element column test. Its increment/equality expressions are unchanged; bounded tests/sanitizers pass. No suppression added; recorded in review.

Remaining risks/next steps:
1. Host cache, per-scalar global truncation and non-atomic representation reference counts still require external synchronization. Prepared evaluation avoids this mutable shared state; callers need disjoint workspaces.
2. TpsData::build mutates topOrder before complete table construction; allocation failure can leave partial unrecoverable cache state. Follow-up should construct replacement tables transactionally and inject failures in tests. Not changed as part of readability cleanup.
3. GPU compiler/hardware testing and realistic performance benchmarks remain outstanding. CPU tests cannot establish CUDA/HIP coverage or performance.
4. OPALX adapters still own coordinates/references, memory/lifetimes, scheduling, apertures/loss handling and space-charge splitting. No MPI dependency/rank behavior exists in this standalone library; OPALX integration/rank tests remain separate.
5. Legacy Doxygen coverage is improved but not exhaustive; warning-free EXTRACT_ALL is not proof of complete API contracts.

Prior prepared-map implementation state retained below for takeover details.

---

# Prepared-map primitive complete — 2026-11-24

User requested immutable prepared map Views and allocation-free device-callable single-particle evaluation with unit tests, before OPALX takeover. Implemented standalone in /Users/adelmann/git/opal-tps. OPALX /Users/adelmann/git/opalx-tps unchanged/clean. No code moved, commits or pushes. Original baseline verified unchanged against Git revision 1c440f70a1c85aa4bfc20d415fbf3725144a5e98.

New files/API:
- src/tps/DeviceMap.hpp: independent kernel-facing header. float/double DeviceMapView with private const-only coefficient/parent/variable Views and shape/workspace queries; default handle unprepared. DeviceSpan is non-owning positive-stride pointer/extent descriptor, adaptable from rank-one Views/subviews and Kokkos::Array. evaluate_one is KOKKOS_INLINE_FUNCTION/noexcept; no allocation, host cache, global precision, synchronization or exceptions.
- src/tps/PreparedMap.hpp: PreparedMap<T,ExecutionSpace> snapshots Map context, scans nonzero coefficients and builds shared topological monomial closure. Node zero is constant one; subsequent node=parent*input[variable]. Parent chains preserve needed powers (e.g. x^5). Coefficients output-major LayoutRight. All data uploaded to selected execution space with detached uninitialized host mirrors, explicit deep_copy(execution,...) and fence. This avoids cross-queue initialization races. Host metadata stays outside device handle.
- src/tps/tps.hpp includes preparation API.

Contract: workspace needs monomial_count+output_size entries per concurrent evaluation. Inputs/outputs may overlap; workspace must be disjoint from both and other evaluations. Dimensions/capacity/pointer/stride/nonfinite input and arithmetic checked with EvaluationStatus. Output staged and committed only after success, unchanged for all reported failures; workspace unspecified after arithmetic failure. Actual memory accessibility/extents/lifetimes/representable offsets remain caller obligations. Status is not an aperture/physical-validity or truncation-error assessment. Copies of the read-only handle retain allocations after host/source destruction; keep handles/buffers alive until kernels finish and release before Kokkos finalize.

Tests/examples:
- tests/prepared_map.cpp compares Kokkos kernel output with host Map and independent analytic polynomial for float/double, 37 strided LayoutLeft particles, rectangular mixed/constant/zero-output maps, nonlinear x^5 parents and shared xy term (10 planned nodes), in-place evaluation and source/owner destruction. Static checks verify read-only View element types.
- Failure tests: unprepared handle, dimensions, short workspace, null/zero-stride buffers, NaN/Inf input, monomial overflow, accumulation overflow after a prior output, nonfinite preparation coefficients. All error outputs remain unchanged. Kokkos Tools allocation callback observes zero events around direct evaluator call.
- tests/device_map_header.cpp compiles kernel interface alone, rejecting unsupported complex/int tracking scalar types.
- examples/prepared_evaluation.cpp compiles/runs as prepared_example; minimal one-particle launch, not OPALX batch scheduling.
- CMake registrations prepared_map/prepared_example. docs/mathematics.dox has prepared_map_api with recurrence, layout, workspace, status and lifetime contract; README updated.

Validation (final source): all 26 CTest cases pass Apple Clang Serial Release, GCC15 OpenMP Release (1/2 threads), Serial Debug ASan+UBSan (detect_leaks=0 unsupported platform leak detector, halt_on_error=1), and C++23 Release. Existing double tolerance2e-13 unchanged; new float tolerance3e-6 for bounded low-order float roundoff. Installed fresh package /tmp/tps-prepared-install consumed via find_package(TPS)/TPS::tps; prepared example gives0.5 -0.55. Doxygen warning-free and prepared_map_api.html generated. Source reviewed, baseline byte verification and clean OPALX status confirmed. Initial allocation-test fixture had too few workspace entries; corrected fixture capacity, no library validation weakened.

Remaining/next: GPU hardware/compiler validation not performed (no GPU runner available). No throughput or optimal evaluation-plan claim. OPALX must supply particle Views, scheduling, workspace placement, conversions, validity/aperture/loss handling and space-charge split orchestration. Host construction/composition/cache still require external synchronization; prepared evaluation itself has no mutable shared state. No field-map construction, eigen/normal-form analysis or batch tracker added here. Ready for review/takeover and GPU CI/integration tests.

Follow-up explanation of concurrency concern: traced ScopedMapOrder/global truncOrder, shared TpsData table growth/readers, non-atomic TpsRep copy-on-write refcounts, and prepared evaluator independence. No concurrency fix attempted. During tracing found Tps.hpp serialization still calls strcmp; restored its direct <cstring> dependency that the review had incorrectly removed. Numerical target rebuilt; targeted numerical/multiplication/substitution checks rerun. This is an include-only correction; baseline untouched.
