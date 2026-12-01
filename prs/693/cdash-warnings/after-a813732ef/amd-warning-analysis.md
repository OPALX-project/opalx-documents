# AMD/MI300 warning analysis — 2026-11-26

Analysis only; no source, dependency, build flag or CI changes. Checkout clean at a813732ef4f994631cced384fd8ddade790601ca. GitHub status for that commit is success for OpenMP, MI300 and GH200. Raw MI300 diagnostic paths include build-a813732e; this verifies the requested branch revision independently of cached runtime version strings.

## Observed results

MI300 ROCm6.3.3 builds4639632(Release4ranks),4639666(Release1rank),4639669(Debug1rank) each compile without errors and pass all173tests, with zero failed/not-run tests. All three capture50 diagnostic records. Current OpenMP and GH200 configurations also each pass173tests and record zero build warnings. This is compiler-warning cleanup; the prior Enge Release equality failure and Debug timeouts are no longer present on this commit.

Each captured MI300 set consists of46 unused-parameter warning records from src/Algorithms/TrackReferenceStep.h, one unused-variable warning from upstream KokkosBatched_Getrf_Serial_Internal.hpp:207, and three template-instantiation notes. The count reaches the existing50-record capture cap, so it is not a complete inventory of a potentially longer compiler log. The46 parameter records correspond to20 distinct parameter locations repeated across translation units; the raw notes account for LinearSolve.hpp/TpsLinearMapAlgebra.cpp entries. After normalizing the build-directory hash, the captured Release diagnostic multiset exactly matches the earlier e5f18a49 build4639223. No captured diagnostic is introduced by the TW geometry changes.

## OPALX HostPolicy parameters

rf_event::HostPolicy is a host adapter for magneticAdvance, planeDistance, inProfile, applyKick, wasVisited, mark and onAccepted callbacks. Its seven methods are KOKKOS_INLINE_FUNCTION because the event-step template is shared with device policies. Actual callback use lies inside KOKKOS_IF_ON_HOST, and the corresponding device body aborts with RF host policy called on device.

Kokkos_Macros.hpp explicitly expands KOKKOS_IF_ON_HOST to an empty block when __HIP_DEVICE_COMPILE__ is defined; the compiler therefore sees unused method arguments in the device pass. The host pass uses them to invoke callbacks. They are required API parameters, not dead tracking data. HIP Clang diagnoses these unused arguments; absence of the same warnings under NVCC does not change this explanation. Removing the parameters or the host/device guards would damage the shared policy interface or expose std::function host callbacks to device compilation.

Smallest safe cleanup: document this dual-compilation intent and use narrowly scoped [[maybe_unused]] on the affected HostPolicy parameters, keeping all host callback logic and the device abort unchanged. An alternative is explicit device-only void uses, but it adds repetitive code. Existing TestRFEventStep compares host/device policy outcomes and TestTrackReferenceStep covers host transport; use these plus the full suite and HIP CI when implementing a cleanup. No parameter values, RF equations, ordering, tolerances or execution behavior should change.

## Upstream Kokkos Kernels variable

The device-compatible Getrf internal implementation constructs A0 as a subview of A_current at line207 and never reads it. It uses A1 and the smaller A00/A01/A10/A11 subviews elsewhere; the corresponding host-recursive implementation does use its separate A0. This is a real unused local temporary in fetched dependency code. The three notes show instantiation through KokkosBatched::SerialGetrf, tps::LUFactorization and TpsLinearMapAlgebra. They are not three additional TPS bugs or unused TPS classes.

SerialGetrf selects host/device implementations through Kokkos guards. Instantiating its device-compatible body in a HIP compile does not establish that host TPS map analysis executes on the GPU. Current host call uses HostSpace views. There is no evidence of a complex-type mismatch, erroneous pivoting or a numerical failure in these diagnostics.

Handle A0 through an upstream correction or an explicitly reviewed dependency patch; do not modify fetched _deps files during ordinary OPALX warning cleanup. Changing solver algorithms or globally disabling unused-variable diagnostics would be disproportionate to this issue.

## Evidence

Saved dashboard.json, query.graphql, raw build JSON for all three MI300 configurations, and warning-inventory.csv. Local primary source inspected: TrackReferenceStep.h:180..234; TPS LinearSolve.hpp:33; Kokkos_Macros.hpp guarded definitions; KokkosBatched_Getrf_Serial_Internal.hpp:207 and SerialGetrf_Serial_Impl.hpp:47..49. No new tests run for this read-only analysis.

Build links: https://my.cdash.org/builds/4639632/build, https://my.cdash.org/builds/4639666/build, https://my.cdash.org/builds/4639669/build .
